"""Optional UI smoke test. Playwright + Chromium are test tools, not app dependencies."""
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import tempfile
import threading
from playwright.sync_api import sync_playwright, expect

HERE = Path(__file__).resolve().parents[1] / 'docs'
SCREENSHOTS = os.environ.get('RR_SCREENSHOTS_DIR')
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass
handler = functools.partial(Quiet, directory=HERE)
server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:' + str(server.server_port)
try:
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        browser = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN') or None)
        page = browser.new_page(viewport={'width': 1200, 'height': 980})
        errors, urls = [], []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: urls.append(r.url))
        page.goto(base)
        page.get_by_role('button', name='Try fictional sample').click()
        expect(page.locator('#count')).to_have_text('4 findings')
        if SCREENSHOTS: page.screenshot(path=Path(SCREENSHOTS)/'desktop.png', full_page=True)
        page.get_by_role('button', name='Broken 1').click()
        expect(page.locator('.hit')).to_have_count(1)
        with page.expect_download() as downloaded:
            page.locator('#export').click()
        report=json.loads(Path(downloaded.value.path()).read_text())
        assert len(report['findings'])==4 and 'raw.githubusercontent' not in json.dumps(report)
        repo=Path(tmp)/'demo'
        (repo/'.github/workflows').mkdir(parents=True)
        (repo/'.github/workflows/test.yml').write_text('steps:\n- uses: example-old-username/build@v2')
        (repo/'README.md').write_text('https://github.com/example-old-username/tool?private=SECRET_FIXTURE')
        (repo/'credentials.json').write_text('EXCLUDED')
        # Real folder selection: nested composite manifests are allowed, but
        # neighboring .github files and hidden/secret/vendor children are not.
        action_paths = [
            '.github/actions/compile/action.yml',
            '.github/actions/tools/lint/action.yaml',
        ]
        excluded_paths = [
            '.github/actions/action.yml',
            '.github/actions/compile/.hidden/action.yml',
            '.github/actions/secrets/action.yml',
            '.github/actions/vendor/action.yml',
            '.github/actions/build/action.yml',
            '.github/actions/compile/action.yml.bak',
            '.github/other/compile/action.yml',
        ]
        for path in action_paths + excluded_paths:
            target = repo/path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text('runs:\n  using: composite\n  steps:\n    - uses: example-old-username/build@v2\n')
        page.locator('#folder').set_input_files(repo)
        page.locator('.primary').click()
        expect(page.locator('#count')).to_have_text('4 findings')
        expect(page.locator('#status')).to_contain_text('8 excluded')
        expect(page.locator('.hit').filter(has_text='.github/workflows/test.yml:2')).to_have_count(1)
        expect(page.locator('.hit').filter(has_text='README.md:1')).to_have_count(1)
        for path in action_paths:
            expect(page.locator('.hit').filter(has_text=path+':4')).to_have_count(1)
        with page.expect_download() as downloaded:
            page.locator('#export').click()
        report = json.loads(Path(downloaded.value.path()).read_text())
        assert len(report['findings']) == 4
        assert all(path not in {f['path'] for f in report['findings']} for path in excluded_paths)
        assert 'example-old-username/build@v2' not in json.dumps(report)
        page.locator('#files').set_input_files(repo/'README.md')
        page.locator('.primary').click()
        expect(page.locator('#count')).to_have_text('1 finding')
        assert 'SECRET_FIXTURE' not in page.locator('body').inner_text()
        page.locator('#files').set_input_files({'name':'references.md','mimeType':'text/plain',
            'buffer':b'ssh://git@ssh.github.com:443/example-old-username/tool.git\nhttps://redirect.github.com/example-old-username/tool/issues/1?private=SECRET_FIXTURE'})
        page.locator('.primary').click()
        expect(page.locator('#count')).to_have_text('2 findings')
        expect(page.get_by_role('button',name='Redirect 2')).to_be_visible()
        with page.expect_download() as downloaded:
            page.locator('#export').click()
        report=json.loads(Path(downloaded.value.path()).read_text())
        assert [(f['risk'], f['rule'], f['line']) for f in report['findings']] == [('redirect','repository',1),('redirect','repository',2)]
        assert all(value not in json.dumps(report) for value in ('ssh.github.com','redirect.github.com','SECRET_FIXTURE'))
        # Artificially hold a selected File read to verify abandoned scans stop
        # before another file and the controls prevent overlapping scans.
        page.locator('#files').set_input_files([
            {'name':'one.md','mimeType':'text/plain','buffer':b'@example-old-username'},
            {'name':'two.md','mimeType':'text/plain','buffer':b'@example-old-username'}])
        page.evaluate('''() => {
            window.readNames = [];
            const read = File.prototype.arrayBuffer;
            File.prototype.arrayBuffer = function () {
                readNames.push(this.name);
                return new Promise(resolve => {
                    window.resumeRead = () => resolve(read.call(this));
                });
            };
            window.restoreRead = () => { File.prototype.arrayBuffer = read; };
        }''')
        page.locator('.primary').click()
        expect(page.locator('.primary')).to_be_disabled()
        expect(page.locator('#sample')).to_be_disabled()
        page.locator('#old').fill('other-labs')
        expect(page.locator('#status')).to_have_text('Stopping previous scan…')
        page.evaluate('resumeRead()')
        expect(page.locator('.primary')).to_be_enabled()
        expect(page.locator('#sample')).to_be_enabled()
        expect(page.locator('#report')).to_be_hidden()
        assert page.evaluate('readNames.length') == 1
        page.evaluate('restoreRead()')
        # Keyboard pagination should focus the first newly shown row rather
        # than leaving focus on the document body when the old button is removed.
        page.locator('#old').fill('example-old-username')
        page.locator('#files').set_input_files({'name':'many.md','mimeType':'text/plain',
            'buffer':b'@example-old-username\n'*85})
        page.locator('.primary').click()
        expect(page.locator('#count')).to_have_text('85 findings')
        for previous, total in ((40,80),(80,85)):
            more=page.get_by_role('button',name='Show more findings')
            more.focus()
            more.press('Enter')
            expect(page.locator('.hit')).to_have_count(total)
            expect(page.locator('.hit').nth(previous)).to_be_focused()
            expect(page.locator('.hit').nth(previous)).to_contain_text(f'many.md:{previous+1}')
        expect(page.get_by_role('button',name='Show more findings')).to_have_count(0)
        page.get_by_role('button',name='Clear scan and selection').click()
        expect(page.locator('#report')).to_be_hidden()
        expect(page.locator('#findings')).to_be_empty()
        expect(page.locator('#categories')).to_be_empty()
        expect(page.locator('#selection')).to_have_text('Nothing selected.')
        for field in ('old','new','files','folder'):
            assert page.locator('#'+field).input_value() == ''
        page.set_viewport_size({'width':390,'height':844})
        page.locator('#sample').click()
        expect(page.locator('#count')).to_have_text('4 findings')
        assert page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth')
        if SCREENSHOTS: page.screenshot(path=Path(SCREENSHOTS)/'mobile.png',full_page=True)
        assert not errors,errors
        assert all(u.startswith(base+'/') for u in urls),urls
        page.goto((HERE/'index.html').as_uri())
        page.locator('#sample').click(timeout=3000)
        expect(page.locator('#count')).to_have_text('4 findings',timeout=3000)
        browser.close()
        print('Chromium passed: sample, filters, full JSON export, real folder selection and exclusions, file selection, scan cancellation, no external requests, desktop/mobile layout, offline file:// opening.')
finally:
    server.shutdown()
