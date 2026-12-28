import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import renameradar as rr

OLD,NEW="before-labs","after-labs"
SCRIPT = Path(rr.__file__).resolve()

class Rules(unittest.TestCase):
    def setUp(self):
        self.d = rr.Detector(OLD)

    def test_examples(self):
        cases = [
            ("docs/notes.md","[@Before-Labs](https://github.com/BEFORE-LABS)","profile mention"),
            ("docs/notes.md","https://github.com/before-labs/r/tree/main","repository"),
            ("docs/notes.md","https://gist.github.com/before-labs/abcdef","gist"),
            ("src/x.py",'a="https://api.github.com/repos/before-labs/r"',"api"),
            ("docs/notes.md","https://raw.githubusercontent.com/before-labs/r/main/a","raw"),
            ("build.py",'if data.get("full_name") != "before-labs/my.repo":',"slug"),
            ("package.json",'  "repository": "before-labs/my.repo"',"slug"),
            ("Dockerfile","FROM ghcr.io/before-labs/image:latest","package"),
            ("pom.xml","https://maven.pkg.github.com/before-labs/repo","package"),
            (".github/CODEOWNERS","/core @Before-Labs # @someone","codeowners"),
            (".github/actions/step/action.yml","    - uses: 'before-labs/r/f@ref'","workflow"),
            (".github/workflows/test.yml","    uses: before-labs/r/.github/workflows/test.yml@01234","workflow"),
            ("docs/notes.md","git@github.com:Before-Labs/r.git","repository"),
            ("README.md","ssh://git@ssh.github.com:443/Before-Labs/r.git","repository"),
            ("README.md","https://redirect.github.com/Before-Labs/r/issues/1","repository"),
            ("README.md","https://before-labs.github.io/r","pages"),
            ("README.md","Visit before-labs.github.io","pages"),
            ("README.md","https://api.github.com/users/Before-Labs","api"),
            ("README.md","https://codeload.github.com/Before-Labs/demo/tar.gz/v1","raw"),
            ("README.md","https://gist.githubusercontent.com/Before-Labs/id/raw","gist"),
            ("README.md","10+Before-Labs@users.noreply.github.com","noreply"),
            ("README.md","before-labs@users.noreply.github.com","noreply"),
            ("package.json",'"dep": "github:before-labs/pkg#v1"',"package"),
            ("package.json",'"@before-labs/pkg": "^1.0.0"',"package"),
            ("package.json",'"url": "https://npm.pkg.github.com/@before-labs/pkg"',"package"),
            ("source.py",'repo = "before-labs/project"',"slug"),
            ("source.py",'repo = "git+https://github.com/before-labs/project.git"',"repository"),
        ]
        for path,s,want in cases:
            with self.subTest(s=s):
                self.assertEqual(self.d.detect(path,s),set(want.split()))

    def test_no_false_positives(self):
        cases = [
            ("src/x.yaml","uses: before-labs/r@ref"),
            (".github/workflows/test.yml","# uses: before-labs/r@ref"),
            (".github/workflows/test.yml","uses: ./before-labs/r@ref"),
            ("README.md","https://example.net/@before-labs"),
            ("README.md","https://github.com.evil.example/before-labs/r"),
            ("README.md","ssh://git@ssh.github.com.evil.example:443/before-labs/r.git"),
            ("README.md","ssh://git@ssh.github.com:22/before-labs/r.git"),
            ("README.md","ssh://git@ssh.github.com:oops/before-labs/r.git"),
            ("README.md","ssh://other@ssh.github.com:443/before-labs/r.git"),
            ("README.md","https://ssh.github.com:443/before-labs/r.git"),
            ("README.md","ssh://git@ssh.github.com:443/before-labs-other/r.git"),
            ("README.md","ssh://git@ssh.github.com:443/before-labs"),
            ("README.md","https://redirect.github.com.evil.example/before-labs/r/issues/1"),
            ("README.md","https://redirect.github.com/new/r?url=https://github.com/before-labs/r"),
            ("README.md","https://redirect.github.com/before-labs-other/r/issues/1"),
            ("README.md","ssh://git@redirect.github.com/before-labs/r.git"),
            ("README.md","https://example.test/https://github.com/before-labs/r"),
            ("README.md","https://github.com/new/r?url=https://github.com/before-labs/r"),
            ("README.md","https://github.com/before-labs-x/r"),
            ("README.md","@before-labs-other x@before-labs.io"),
            ("README.md","file before-labs/my-file.txt"),
            ("CODEOWNERS","* @else # @before-labs"),
            ("CODEOWNERS","@before-labs/r @else"),
            ("README.md","https://before-labs.github.io.example.com"),
            ("README.md","https://a.before-labs.github.io/page"),
            ("README.md","https://example.com/before-labs.github.io"),
            ("README.md","ftp://example.com/github:before-labs/project"),
            ("README.md","Xbefore-labs@users.noreply.github.com"),
            ("README.md","https://before-labs@users.noreply.github.com.evil"),
            ("README.md",'"before-labs/project"'),
            ("source.py",'repo = "before-labs/project/file"'),
            ("package.json",'"@before-labs-other/pkg": "1.0.0"'),
        ]
        for path,s in cases:
            with self.subTest(s=s):
                self.assertFalse(self.d.detect(path,s))

class Integration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name).resolve()/"repo"
        self.root.mkdir()
        self.env = dict(os.environ,GIT_CONFIG_GLOBAL=os.devnull,GIT_CONFIG_NOSYSTEM="1")
        self.git("init","-q","--template=")
    def git(self,*args):
        return subprocess.run(["git","-C",str(self.root),*args],capture_output=True,check=True,env=self.env)
    def write(self, name, content, track=True):
        p=self.root/name
        p.parent.mkdir(parents=True,exist_ok=True)
        if isinstance(content,str):
            p.write_text(content,encoding="utf-8")
        else:
            p.write_bytes(content)
        if track:
            self.git("add","--",name)
    def run_cli(self, *args, want):
        r=subprocess.run([sys.executable,str(SCRIPT),"--old",OLD,"--new",NEW,"--repo",str(self.root),*args],capture_output=True,text=True,cwd=self.tmp.name)
        self.assertEqual(r.returncode,want,r.stdout+r.stderr)
        return r.stdout
    def report(self, want=1):
        return json.loads(self.run_cli("--format","json",want=want))["repositories"][0]

    def test_real_cli_and_no_secret_echo(self):
        self.write("README.md","intro\nhttps://user:NEVER-PRINT-THIS@github.com/before-labs/demo?secret=SECOND-SECRET\n")
        self.write("invisible.md","@before-labs\n",False)
        self.write("credentials.json",'{"url":"https://github.com/before-labs/secret"}')
        self.git("remote","add","origin","git@github.com:before-labs/demo.git")
        self.git("remote","set-url","--push","origin","https://user:VERYSECRET@github.com/before-labs/demo.git")
        with (self.root/".git"/"config").open("a") as f:
            f.write('\n[include]\n path = never-read.cfg\n')
        (self.root/".git"/"never-read.cfg").write_text('[remote "leak"]\n url = https://github.com/before-labs/hidden\n')
        before = {p:hashlib.sha256(p.read_bytes()).digest() for p in (self.root/".git/index", self.root/".git/config",self.root/"README.md")}
        raw=self.run_cli("--format","json",want=1)
        self.assertEqual(raw,self.run_cli("--format","json",want=1))
        for bad in ["NEVER-PRINT","SECOND-SECRET","VERYSECRET","never-read","hidden","invisible",str(self.root)]:
            self.assertNotIn(bad,raw)
        found=json.loads(raw)["repositories"][0]["findings"]
        self.assertEqual([x["category"] for x in found],["repository","remote","remote"])
        self.assertEqual(found[0]["line"],2)
        self.assertEqual(json.loads(raw)["repositories"][0]["skipped"]["config-include-not-read"],1)
        self.assertTrue(all(hashlib.sha256(p.read_bytes()).digest()==h for p,h in before.items()))
    def test_ssh_https_port_and_redirect_host(self):
        self.write("README.md", "ssh://git@ssh.github.com:443/before-labs/project.git\nhttps://redirect.github.com/before-labs/project/issues/1?private=SECRET_FIXTURE\n")
        self.git("remote", "add", "private-remote-name", "ssh://git@ssh.github.com:443/before-labs/remote.git")
        self.git("remote", "set-url", "--push", "private-remote-name", "ssh://git@ssh.github.com:443/before-labs/push.git")
        raw = self.run_cli("--format", "json", want=1)
        findings = json.loads(raw)["repositories"][0]["findings"]
        self.assertEqual([(f["path"], f["category"], f["risk"]) for f in findings],
            [("README.md", "repository", "redirect")] * 2 + [(".git/config", "remote", "redirect")] * 2)
        for value in ("ssh.github.com", "redirect.github.com", "SECRET_FIXTURE", "private-remote-name", "remote.git", "push.git"):
            self.assertNotIn(value, raw)
        self.run_cli("--strict", "--fail-on", "broken", want=0)

    def test_no_findings_then_uncommitted_working_copy(self):
        self.write("README.md","clean")
        self.report(0)
        self.write("README.md","@before-labs",False)
        self.assertEqual(self.report()["findings"][0]["category"],"mention")
    def test_index_versions(self):
        self.write("docs/near/file.md","@before-labs")
        self.write("docs/next/file.md","@before-labs")
        for ver in (2,3,4):
            self.git("update-index","--index-version",str(ver))
            with self.subTest(ver=ver):
                self.assertEqual(2,len(self.report()["findings"]))
    def test_sha256_index(self):
        self.root=Path(self.tmp.name).resolve()/"sha256"
        self.root.mkdir()
        try:
            self.git("init","-q","--template=","--object-format=sha256")
        except subprocess.CalledProcessError:
            self.skipTest("local Git does not support SHA-256 repositories")
        self.write("README.md","@before-labs")
        self.assertEqual(self.report()["findings"][0]["category"],"mention")

    def test_unsupported_index_fails_closed(self):
        self.write("README.md","@before-labs")
        self.git("update-index","--split-index")
        self.assertEqual(self.report(2)["errors"],["unsupported-index-extension"])
        self.assertIn("unsupported Git index extension", self.run_cli(want=2))
    def test_wrong_folder_has_actionable_diagnostic(self):
        folder = self.root / "private-subfolder"
        folder.mkdir()
        self.root = folder
        report = self.report(2)
        self.assertEqual(report["errors"], ["missing-git-directory"])
        self.assertTrue(report["coverage_incomplete"])
        self.assertEqual(report["findings"], [])
        out = self.run_cli(want=2)
        self.assertIn("Select the repository root", out)
        self.assertIn("Exit status: 2", out)
        for diagnostic in (out, json.dumps(report)):
            self.assertNotIn("private-subfolder", diagnostic)
            self.assertNotIn(str(folder), diagnostic)

    def test_worktree_pointer_is_not_read_and_has_guidance(self):
        # A Git worktree stores a pointer in .git instead of a directory.
        folder = self.root / "worktree"
        folder.mkdir()
        (folder / ".git").write_text("gitdir: ../PRIVATE_POINTER", encoding="utf-8")
        self.root = folder
        self.assertEqual(self.report(2)["errors"], ["requires-standard-checkout"])
        out = self.run_cli(want=2)
        self.assertIn("Use a standard local clone", out)
        self.assertNotIn("PRIVATE_POINTER", out)

    def test_empty_checkout_has_missing_index_guidance(self):
        self.assertEqual(self.report(2)["errors"], ["missing-index"])
        self.assertIn("empty repositories without an index", self.run_cli(want=2))

    def test_vendor_and_build_exclusions(self):
        for name in ("vendor","dist","node_modules","build","target"):
            self.write(name+"/README.md","@before-labs")
        self.assertEqual(self.report(0)["skipped"],{"excluded-type-or-name":5})

    def test_remote_config_skips_rewrite_and_continuation(self):
        self.write("README.md","clean")
        config = self.root/".git"/"config"
        with config.open("a") as f:
            f.write('[url "https://github.com/before-labs/"]\n insteadOf = local:\n')
            f.write('[remote.origin]\n url = https://github.com/before-labs/r\n')
            f.write('[remote "multiline"]\n url = https://github.com/before-labs/' + chr(92) + '\n a\n')
        r=self.report()
        self.assertEqual(len(r["findings"]),1)
        self.assertEqual(r["skipped"],{"config-multiline-not-read":2,"config-url-rewrite-not-resolved":1})

    def test_binary_and_oversize(self):
        self.write("data.txt",b"@before-labs\0")
        self.write("large.txt",b"a"*(rr.FILE_LIMIT+1))
        self.assertEqual(self.report(0)["skipped"],{"binary":1,"oversize":1})
    @unittest.skipIf(os.name=="nt","symlink test requires symlink privilege")
    def test_no_path_traversal(self):
        self.write("docs/README.md","clean")
        self.write("a.md","clean")
        outside = Path(self.tmp.name)/"elsewhere"
        outside.mkdir()
        (outside/"README.md").write_text("@before-labs")
        (self.root/"docs"/"README.md").unlink()
        (self.root/"docs").rmdir()
        (self.root/"docs").symlink_to(outside,target_is_directory=True)
        (self.root/"a.md").unlink()
        (self.root/"a.md").symlink_to(outside/"README.md")
        self.assertFalse(self.report(0)["findings"])
    def test_default_current_checkout(self):
        self.write("README.md","@before-labs")
        run = subprocess.run([sys.executable,str(SCRIPT),"--old",OLD,"--new",NEW,"--format","json"],
                             cwd=self.root,capture_output=True,text=True)
        self.assertEqual(run.returncode,1)
        self.assertEqual(json.loads(run.stdout)["repositories"][0]["findings"][0]["category"],"mention")

    def test_strict_only_uncertain_skips(self):
        self.write("README.md","clean")
        self.write("credentials.json","secret")
        self.write("binary.txt",b"\0")
        r = json.loads(self.run_cli("--strict","--format","json",want=0))
        self.assertEqual(r["schema_version"],2)
        self.assertTrue(r["strict"])
        self.assertEqual(r["exit_status"],0)
        self.assertFalse(r["repositories"][0]["coverage_incomplete"])
        self.write("oversize.md",b"a"*(rr.FILE_LIMIT+1))
        self.write("too-long.md","x"*8193)
        self.write("utf16.txt","abc".encode("utf-16"))
        self.write("removed.md","clean")
        (self.root/"removed.md").unlink()
        normal = json.loads(self.run_cli("--format","json",want=0))
        strict = json.loads(self.run_cli("--strict","--format","json",want=2))
        expected = {"oversize":1,"long-line":1,"non-utf8-text":1,"missing-or-inaccessible":1}
        for report in (normal, strict):
            self.assertTrue(report["repositories"][0]["coverage_incomplete"])
            self.assertEqual(report["repositories"][0]["uncertain_skips"],expected)
        self.assertEqual(strict["exit_status"],2)
        self.assertEqual(normal["exit_status"],0)
        self.write("README.md","@before-labs",False)
        self.run_cli("--strict",want=2)
        self.run_cli(want=1)

    def test_strict_config_directives(self):
        self.write("README.md","clean")
        with (self.root/".git"/"config").open("a") as f:
            f.write('[include]\n path = secret.cfg\n')
            f.write('[remote "private"]\n url = alias:before-labs/project\n')
        report = json.loads(self.run_cli("--strict","--format","json",want=2))
        self.assertEqual(report["repositories"][0]["uncertain_skips"],
                         {"config-include-not-read":1,"config-remote-url-not-parsed":1})
        self.assertNotIn("secret.cfg", json.dumps(report))

    def test_text_prioritizes_breakage(self):
        self.write("README.md","@before-labs\nhttps://github.com/before-labs\n")
        out = self.run_cli(want=1)
        self.assertIn("broken: 1 | identity: 1 | redirect: 0 | review: 0",out)
        self.assertLess(out.index("[broken/profile]"),out.index("[identity/mention]"))
        self.assertIn("Exit status: 1",out)

    def test_argument_errors_do_not_echo_raw_values(self):
        marker = "sensitive-private-raw-value"
        for args in (["--format",marker], [marker], ["--new",marker+"!"]):
            run = subprocess.run([sys.executable,str(SCRIPT),"--old",OLD,"--new",NEW,*args],capture_output=True,text=True)
            self.assertEqual(run.returncode,2)
            self.assertNotIn(marker,run.stdout+run.stderr)

    def test_colors_and_plain_output(self):
        self.write("README.md","https://github.com/before-labs")
        for args in (["--color","auto"],["--color","never"],["--format","json","--color","always"]):
            self.assertNotIn(chr(27),self.run_cli(*args,want=1))
        colored = self.run_cli("--color","always",want=1)
        self.assertIn(chr(27)+"[91m[broken/profile]",colored)
        with patch.dict(os.environ, {"NO_COLOR":"1"}), patch.object(sys.stdout,"isatty",return_value=True):
            self.assertFalse(rr.color_enabled("auto"))
            self.assertTrue(rr.color_enabled("always"))
        with patch.dict(os.environ, {"TERM":"dumb"},clear=True), patch.object(sys.stdout,"isatty",return_value=True):
            self.assertFalse(rr.color_enabled("auto"))

    @unittest.skipIf(os.name=="nt","control characters not allowed in Windows filenames")
    def test_terminal_filename_escape(self):
        filename = "malicious"+chr(27)+"[31m.md"
        self.write(filename,"@before-labs")
        text = self.run_cli("--color","never",want=1)
        self.assertNotIn(chr(27), text)
        self.assertIn(r"malicious\u001b[31m.md",text)

    def test_failure_threshold_review_only(self):
        self.write("README.md","https://before-labs.github.io")
        for threshold, exit_status in (("broken",0),("identity",0),("redirect",0),("review",1)):
            with self.subTest(threshold=threshold):
                data=json.loads(self.run_cli("--format","json","--fail-on",threshold,want=exit_status))
                self.assertEqual(data["fail_on"],threshold)
                self.assertEqual(data["schema_version"],2)
                self.assertEqual(data["exit_status"],exit_status)
                self.assertEqual(len(data["repositories"][0]["findings"]),1)
        self.assertEqual(json.loads(self.run_cli("--format","json",want=1))["fail_on"],"review")
        text=self.run_cli("--color","always","--fail-on","broken",want=0)
        self.assertIn("[review/pages]",text)
        self.assertIn("Failure threshold: broken or higher",text)
        self.assertIn("Exit status: 0",text)

    def test_failure_threshold_hierarchy(self):
        cases=[
            ("https://github.com/before-labs/project",("broken",0),("identity",0),("redirect",1)),
            ("@before-labs",("broken",0),("identity",1),("redirect",1)),
            ("https://github.com/before-labs",("broken",1),("identity",1),("redirect",1)),
        ]
        for body,*thresholds in cases:
            self.write("README.md",body)
            for threshold,code in thresholds:
                with self.subTest(body=body,threshold=threshold):
                    self.run_cli("--fail-on",threshold,want=code)
        self.write("README.md","clean")
        self.run_cli("--fail-on","review",want=0)

    def test_failure_threshold_strict_precedence(self):
        self.write("README.md","https://before-labs.github.io")
        self.write("uninspectable.md","x"*8193)
        self.run_cli("--fail-on","broken",want=0)
        self.run_cli("--fail-on","broken","--strict",want=2)
        self.run_cli("--repo",str(self.root/"missing"),"--fail-on","broken",want=2)
        self.run_cli("--fail-on","not-a-level",want=2)


    def test_bug_report_no_scan_flags_and_no_private_data(self):
        marker = "sensitive-private-raw-value"
        env = dict(os.environ, HOME=marker, USER=marker, USERNAME=marker, HOSTNAME=marker, GITHUB_TOKEN=marker)
        # Non-checkout directory: bug-report must not attempt repository inspection.
        for args in (["--color","always"],["--format","json","--color","always"]):
            run = subprocess.run([sys.executable,str(SCRIPT),"--bug-report",*args],
                                 env=env,cwd=self.tmp.name,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertNotIn(chr(27),run.stdout)
            self.assertNotIn(marker,run.stdout+run.stderr)
            self.assertNotIn(str(self.tmp.name),run.stdout+run.stderr)
            self.assertIn(rr.ISSUES_URL,run.stdout)
            if "--format" in args:
                report=json.loads(run.stdout)
                self.assertEqual(set(report),{"renameradar_version","python_version","os_family","issues_url"})
                self.assertEqual(report["renameradar_version"],rr.VERSION)
                self.assertIn(report["os_family"],{"Windows","Linux","macOS","Other"})
            else:
                self.assertIn("Review and copy",run.stdout)

    def test_scan_requires_both_usernames(self):
        for args in ([],["--old",OLD],["--new",NEW],["--bug-report","--repo",str(self.root)]):
            run = subprocess.run([sys.executable,str(SCRIPT),*args],capture_output=True,text=True)
            self.assertEqual(run.returncode,2)
            self.assertNotIn(str(self.root),run.stdout+run.stderr)


    def test_invalid_args(self):
        self.run_cli("--new",OLD,want=2)
    def test_multiple_repositories(self):
        self.write("README.md","clean")
        # No absolute paths in diagnostics, even for malformed targets.
        out=self.run_cli("--repo",str(self.root/"missing"),"--format","json",want=2)
        self.assertNotIn(str(self.root),out)
        self.assertEqual(len(json.loads(out)["repositories"]),2)

if __name__=="__main__":
    unittest.main()
