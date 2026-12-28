"""RenameRadar: offline, read-only audit of local GitHub username references."""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
from urllib.parse import urlsplit

VERSION = "1.2.1"
ISSUES_URL = "https://github.com/Nullary0/RenameRadar/issues"
RISKS = ("broken", "identity", "redirect", "review")
INTENTIONAL_SKIPS = {"excluded-type-or-name", "tracked-non-file", "binary"}
PALETTE = {"broken":"91", "identity":"93", "redirect":"96", "review":"95", "heading":"1", "muted":"90"}

def color_enabled(mode):
    if mode == "always":
        return True
    if mode == "never" or "NO_COLOR" in os.environ or not sys.stdout.isatty() or os.environ.get("TERM") == "dumb":
        return False
    if os.name == "nt":
        # Conservative ANSI detection: leave classic console output plain.
        return bool(os.environ.get("WT_SESSION") or os.environ.get("ANSICON") or
                    os.environ.get("ConEmuANSI") == "ON")
    return True
INDEX_LIMIT = 16 * 1024 * 1024
FILE_LIMIT = 1024 * 1024
BUDGET = 64 * FILE_LIMIT
ERROR_HINTS = {
    "invalid-or-linked-root": "Choose an existing local folder that is not linked or reached through a link.",
    "missing-git-directory": "Select the repository root (the folder containing .git), not a subfolder or a repository URL.",
    "requires-standard-checkout": "Use a standard local clone with a real .git directory; linked worktrees and linked Git metadata are not scanned.",
    "missing-index": "Use a local checkout with a Git index; empty repositories without an index are outside scope.",
    "unsupported-index-or-limit": "This Git index version or size is outside the scanner's supported limits.",
    "unsupported-index-extension": "This checkout uses an unsupported Git index extension, such as a split or sparse index. Use a standard clone instead.",
    "unavailable-or-invalid-metadata": "Check that the local checkout and its Git metadata are accessible and valid.",
    "read-budget": "The scan reached its total read limit. Findings are partial.",
    "finding-limit": "The scan reached its finding limit. Findings are partial.",
}
RULES = {
    "workflow": ("broken", "Update the uses: owner; verify the action or workflow and preserve the intended ref."),
    "profile": ("broken", "Update the profile URL; the old profile does not redirect."),
    "gist": ("broken", "Update the gist URL; links containing the old username do not redirect."),
    "mention": ("identity", "Review the mention; it no longer identifies the renamed account."),
    "codeowners": ("identity", "Update the owner entry and confirm the new account has write access."),
    "repository": ("redirect", "Update the repository owner; redirects can be superseded."),
    "remote": ("redirect", "Review and update this fetch/push URL before the old namespace is reused."),
    "api": ("review", "Update the API owner and check clients that compare returned repository names."),
    "pages": ("review", "Review the Pages hostname and verify the site configuration."),
    "noreply": ("review", "Check account email and attribution; ID-based addresses differ from legacy addresses. Do not rewrite history automatically."),
    "raw": ("review", "Update the raw-file owner and verify the referenced content."),
    "package": ("review", "Check the transferred package namespace and update consumers."),
    "slug": ("review", "Update the explicit repository identifier; literal string comparisons do not follow redirects."),
}

class AuditError(Exception):
    pass

def linked(s):
    return stat.S_ISLNK(s.st_mode) or bool(getattr(s, "st_file_attributes", 0) & 0x400)

def read_regular(root, rel, cap):
    """Use no-follow openat for every component on POSIX. Never follow reparse points."""
    bits = rel.split("/")
    if not bits or any(not p or p in {".", ".."} or "\\" in p or ":" in p for p in bits):
        raise AuditError("unsafe-path")
    if os.name == "posix":
        opts = os.O_NOFOLLOW | os.O_RDONLY
        fd = os.open(root, opts | os.O_DIRECTORY)
        try:
            for part in bits[:-1]:
                nxt = os.open(part, opts | os.O_DIRECTORY, dir_fd=fd)
                os.close(fd)
                fd = nxt
            target = os.open(bits[-1], opts | os.O_NONBLOCK, dir_fd=fd)
        finally:
            os.close(fd)
        try:
            if not stat.S_ISREG(os.fstat(target).st_mode):
                raise AuditError("nonregular")
            handle = os.fdopen(target, "rb")
        except BaseException:
            os.close(target)
            raise
    else:
        p = root
        for part in bits:
            p = p / part
            if linked(p.lstat()):
                raise AuditError("link")
        if not p.is_file():
            raise AuditError("nonregular")
        handle = p.open("rb")
    with handle:
        s = os.fstat(handle.fileno())
        if not stat.S_ISREG(s.st_mode) or s.st_nlink > 1:
            raise AuditError("nonregular")
        if s.st_size > cap:
            raise AuditError("oversize")
        data = handle.read(cap + 1)
        if len(data) > cap:
            raise AuditError("oversize")
        return data

def paths_from_index(data):
    """Git index v2-v4, SHA-1 or SHA-256. No Git subprocess or repository code."""
    if len(data) < 32 or data[:4] != b"DIRC":
        raise AuditError("invalid-index")
    version, n = struct.unpack_from(">II", data, 4)
    if version not in (2, 3, 4) or n > 10000:
        raise AuditError("unsupported-index-or-limit")
    size = next((h for h, algo in ((20, hashlib.sha1), (32, hashlib.sha256))
                 if algo(data[:-h]).digest() == data[-h:]), None)
    if not size:
        raise AuditError("invalid-or-unchecked-index")
    stop, pos, last, entries = len(data)-size, 12, b"", []
    for _ in range(n):
        start = pos
        head = 40 + size
        if pos + head + 2 > stop:
            raise AuditError("truncated-index")
        mode = struct.unpack_from(">I", data, pos + 24)[0]
        flags = struct.unpack_from(">H", data, pos + head)[0]
        pos += head + 2 + (2 if version >= 3 and flags & 0x4000 else 0)
        prefix = b""
        if version == 4:
            remove = 0
            for _digit in range(8):
                if pos >= stop:
                    raise AuditError("truncated-index")
                b = data[pos]
                pos += 1
                remove = (remove << 7) + (b & 127)
                if b < 128:
                    break
                remove += 1
            else:
                raise AuditError("invalid-index")
            if remove > len(last):
                raise AuditError("invalid-index")
            prefix = last[:len(last)-remove]
        end = data.find(b"\0", pos, min(pos + 8193, stop))
        if end == -1:
            raise AuditError("invalid-index-path")
        last = prefix + data[pos:end]
        pos = end + 1
        if version < 4:
            pos = start + ((pos-start + 7)//8)*8
        entries.append((last, mode, (flags >> 12) & 3))
    while pos < stop:
        if pos + 8 > stop:
            raise AuditError("invalid-index-extension")
        ext, length = struct.unpack_from(">4sI", data, pos)
        if ext[:1].islower():
            raise AuditError("unsupported-index-extension")
        pos += 8 + length
    if pos != stop:
        raise AuditError("invalid-index-extension")
    return entries

TOKEN = re.compile(r"""(?<![A-Za-z0-9._/@:-])(?:[a-z][a-z0-9+.-]*://|git@github\.com:)[^\s<>"'`\[\]{}]+""", re.I|re.ASCII)
NAME = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?"
REPO = r"[a-z0-9_.-]+"
class Detector:
    def __init__(self, owner):
        self.old = owner.lower()
        o = re.escape(owner)
        fl = re.I | re.ASCII
        self.use = re.compile(rf"""^\s*(?:-\s*)?uses\s*:\s*['"]?{o}/{REPO}(?:/[\w./-]+)?@[^\s'"]+""", fl)
        self.at = re.compile(rf"(?<![\w.%+/@-])@{o}(?![\w/-])", fl)
        self.pack = re.compile(rf"(?<![\w./@-])ghcr\.io/{o}/[\w.-]+", fl)
        self.slug = re.compile(rf"""(?:\b(?:full_name|repository|GH_REPO)['"]?\s*(?:==|!=|:|=)\s*|\bget\(\s*['"]full_name['"]\s*\)\s*(?:==|!=)\s*|\bgh\s+[^\n]*?\s(?:-R|--repo)\s+)['"]?{o}/{REPO}(?![\w./-])""", fl)
        self.pages = re.compile(rf"(?<![\w.@/-]){o}\.github\.io(?![\w.-])", fl)
        self.noreply = re.compile(rf"(?<![\w.+-])(?:[0-9]+\+)?{o}@users\.noreply\.github\.com(?![\w.-])", fl)
        self.shortcut = re.compile(rf"(?<![\w./@-])github:{o}/{REPO}(?![\w./-])", fl)
        self.quoted = re.compile(rf"""(?<![\w.])(['"]){o}/{REPO}\1""",fl)
        self.scope = re.compile(rf"""(['"])@{o}/[\w.-]+\1""", fl)
        self.ghpkg = re.compile(rf"(?<![\w./-])(?:docker|npm|maven|nuget|rubygems)\.pkg\.github\.com/{o}/[\w.-]+", fl)

    def url(self, token):
        token = token.rstrip(".,;:!)")
        if token.lower().startswith("git@github.com:"):
            token = "ssh://git@github.com/" + token[len("git@github.com:"):]
        try:
            u = urlsplit(token)
            if u.scheme.lower() not in {"http","https","git","ssh","git+https","git+ssh"}:
                return None
            host = (u.hostname or "").lower()
            # GitHub documents this alternate SSH endpoint over TCP port 443.
            if host == "ssh.github.com" and (u.scheme.lower() != "ssh" or u.username != "git" or u.password or u.port != 443):
                return None
        except ValueError:
            return None
        parts = u.path.strip("/").split("/")
        old = self.old
        if host == old + ".github.io":
            return "pages"
        if host in {"www.github.com", "github.com"} and parts[0].lower() == old:
            return "profile" if len(parts) == 1 else "repository"
        if host == "ssh.github.com" and parts[0].lower() == old and len(parts) == 2 and parts[1]:
            return "repository"
        if host == "redirect.github.com" and u.scheme.lower() in {"http", "https"} and parts[0].lower() == old and len(parts) >= 2 and parts[1]:
            return "repository"
        if host == "api.github.com" and len(parts) >= 3 and parts[0].lower() == "repos" and parts[1].lower() == old:
            return "api"
        if host == "api.github.com" and len(parts) >= 2 and parts[0].lower() == "users" and parts[1].lower() == old:
            return "api"
        if host == "npm.pkg.github.com" and parts[0].lower() == "@" + old and len(parts) >= 2:
            return "package"
        if parts[0].lower() != old:
            return None
        if host in {"gist.github.com", "gist.githubusercontent.com"}:
            return "gist"
        if host in {"raw.githubusercontent.com","codeload.github.com"} and len(parts) >= 2:
            return "raw"
        if host == "ghcr.io" or host in {"docker.pkg.github.com", "npm.pkg.github.com", "maven.pkg.github.com", "nuget.pkg.github.com", "rubygems.pkg.github.com"}:
            return "package"
        return None

    def detect(self, path, line):
        hits = set()
        # Mask each complete URL, even unrelated domains, before scanning for mentions.
        def mask(m):
            category = self.url(m.group())
            if category:
                hits.add(category)
            return " "
        rest = TOKEN.sub(mask, line)
        pp = PurePosixPath(path)
        workflow = (pp.parent.as_posix() == ".github/workflows" and pp.suffix.lower() in {".yml",".yaml"}) or pp.name in {"action.yml","action.yaml"}
        owners = path in {"CODEOWNERS",".github/CODEOWNERS","docs/CODEOWNERS"}
        if owners:
            fields = rest.partition("#")[0].split()
            if any(f.lower() == "@"+self.old for f in fields[1:]):
                hits.add("codeowners")
        elif pp.suffix.lower() in {".md", ".mdx", ".rst", ".adoc", ".txt"} and self.at.search(rest):
            hits.add("mention")
        if workflow and self.use.search(rest):
            hits.add("workflow")
        if self.pages.search(rest):
            hits.add("pages")
        if self.noreply.search(rest):
            hits.add("noreply")
        if self.pack.search(rest) or self.ghpkg.search(rest) or self.shortcut.search(rest) or (pp.name == "package.json" and self.scope.search(rest)):
            hits.add("package")
        # A quoted owner/repo literal in code/config is only a review candidate,
        # since it may be a filesystem path instead of a GitHub identifier.
        if self.slug.search(rest) or (pp.suffix.lower() not in {".md", ".mdx", ".rst", ".adoc", ".txt"} and self.quoted.search(rest)):
            hits.add("slug")
        return hits

TEXT = set("adoc bash bat c cfg cjs cmake conf cpp cs css csv go gradle h hpp html ini java js json jsx kt lua md mdx mjs mod nix php ps1 py rb rs rst sh sql toml ts tsx txt xml yaml yml".split())
SPECIAL = {"codeowners","dockerfile","makefile","jenkinsfile","gemfile","justfile",".gitmodules","readme","license"}
def eligible(path):
    names = path.lower().split("/")
    name = names[-1]
    if any(n in {"node_modules","vendor","dist","build","target",".venv","venv",".next",".nuxt","coverage","__pycache__"} for n in names[:-1]):
        return False
    if any(n in {".git", ".ssh",".aws",".gnupg",".npmrc",".netrc",".pypirc","kubeconfig"} or n.startswith(".env") or
           re.search(r"(?:^|[_.-])(?:secrets?|credentials?|private[-_]?key|tokens?|passwords?)(?:[_.-]|$)", n) for n in names):
        return False
    return name in SPECIAL or (name.rpartition(".")[1] and name.rpartition(".")[2] in TEXT)

def audit(root, number, detector):
    result = {"repository": number, "findings": [], "scanned_files": 0, "skipped": {}, "errors": []}
    skipped = collections.Counter()
    def hit(path, line, category):
        if len(result["findings"]) >= 10000:
            raise AuditError("finding-limit")
        level, advice = RULES[category]
        result["findings"].append(dict(path=path, line=line, category=category, risk=level, suggestion=advice))
    try:
        # Reject root paths with symlinked ancestors, including junctions under Windows.
        root = Path(os.path.abspath(root))
        if not root.is_dir() or any(linked(p.lstat()) for p in (root, *root.parents)):
            raise AuditError("invalid-or-linked-root")
        metadata = root / ".git"
        try:
            metadata_stat = metadata.lstat()
        except FileNotFoundError:
            raise AuditError("missing-git-directory")
        if linked(metadata_stat) or not stat.S_ISDIR(metadata_stat.st_mode):
            raise AuditError("requires-standard-checkout")
        try:
            index = read_regular(root, ".git/index", INDEX_LIMIT)
        except FileNotFoundError:
            raise AuditError("missing-index")
        entries = paths_from_index(index)
        budget = BUDGET
        for raw, mode, stage in sorted(entries):
            if stage:
                skipped["index-conflict"] += 1
                continue
            if mode not in (0o100644,0o100755):
                skipped["tracked-non-file"] += 1
                continue
            try:
                path = raw.decode("utf8")
            except UnicodeDecodeError:
                skipped["non-utf8-path"] += 1
                continue
            if not eligible(path):
                skipped["excluded-type-or-name"] += 1
                continue
            if budget <= 0:
                raise AuditError("read-budget")
            try:
                data = read_regular(root, path, min(FILE_LIMIT,budget))
            except (OSError, AuditError) as err:
                skipped[err.args[0] if isinstance(err,AuditError) else "missing-or-inaccessible"] += 1
                continue
            budget -= len(data)
            if data.startswith((b"\xff\xfe", b"\xfe\xff", b"\x00\x00\xfe\xff")):
                skipped["non-utf8-text"] += 1
                continue
            if b"\0" in data:
                skipped["binary"] += 1
                continue
            try:
                contents = data.decode("utf-8-sig")
            except UnicodeDecodeError:
                skipped["non-utf8-text"] += 1
                continue
            result["scanned_files"] += 1
            for line_num, line in enumerate(contents.splitlines(),1):
                if len(line)>8192:
                    skipped["long-line"] += 1
                    continue
                if detector.old not in line.lower():
                    continue
                for category in sorted(detector.detect(path, line)):
                    hit(path,line_num,category)
        # Parse only literal remote URL assignments. Never follow include directives,
        # resolve aliases, invoke Git, run filters/hooks/helpers, or print URL values.
        config = read_regular(root, ".git/config", FILE_LIMIT).decode("utf8")
        remote = False
        continuation = False
        for idx, line in enumerate(config.splitlines(),1):
            if continuation or line.rstrip().endswith(chr(92)):
                skipped["config-multiline-not-read"] += 1
                continuation = line.rstrip().endswith(chr(92))
                continue
            if len(line)>8192:
                skipped["long-config-line"] += 1
                continue
            line = line.strip()
            if line.startswith("["):
                if re.match(r"\[(?:include|includeif)(?=[.\s\]])", line, re.I):
                    skipped["config-include-not-read"] += 1
                elif re.match(r"\[url(?=[.\s\]])", line, re.I):
                    skipped["config-url-rewrite-not-resolved"] += 1
                remote = bool(re.fullmatch(r'\[remote(?:\s+"(?:[^"\\]|\\.)+"|\.[^\]\s]+)\](?:\s*[#;].*)?', line, re.I))
            elif remote:
                m = re.match(r"""(?:url|pushurl)\s*=\s*["']?""",line,re.I)
                if m:
                    value = line[m.end():]
                    token = TOKEN.match(value)
                    if token and detector.url(token.group()) == "repository":
                        hit(".git/config",idx,"remote")
                    elif not token:
                        skipped["config-remote-url-not-parsed"] += 1
            elif re.match(r"worktreeConfig\s*=\s*(?:true|yes|on|1)\b",line,re.I):
                skipped["config-worktree-not-read"] += 1
    except (OSError, ValueError, AuditError) as err:
        result["errors"].append(str(err) if isinstance(err,AuditError) else "unavailable-or-invalid-metadata")
    result["skipped"] = dict(sorted(skipped.items()))
    result["uncertain_skips"] = {k:v for k,v in result["skipped"].items() if k not in INTENTIONAL_SKIPS}
    result["coverage_incomplete"] = bool(result["errors"] or result["uncertain_skips"])
    return result

class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse's default diagnostics may echo malformed arguments verbatim.
        super().error("invalid arguments; use --help for valid options and username syntax")

def bug_report(output_format):
    """Report only fixed metadata; do not inspect the current repository or environment."""
    os_family = "Windows" if sys.platform == "win32" else "macOS" if sys.platform == "darwin" else "Linux" if sys.platform.startswith("linux") else "Other"
    report = {
        "renameradar_version": VERSION,
        "python_version": ".".join(map(str, sys.version_info[:3])),
        "os_family": os_family,
        "issues_url": ISSUES_URL,
    }
    if output_format == "json":
        print(json.dumps(report,indent=2))
    else:
        print("RenameRadar bug report")
        print(f"Version: {report['renameradar_version']}")
        print(f"Python: {report['python_version']}")
        print(f"OS: {report['os_family']}")
        print(f"Issues: {ISSUES_URL}")
        print("Review and copy this output into an issue. Describe the problem without sharing private paths, usernames, source or credentials.")
    return 0

def main(argv=None):
    p = SafeParser(description=__doc__,prog="renameradar",allow_abbrev=False)
    p.add_argument("--version",action="version",version="RenameRadar "+VERSION)
    p.add_argument("--old", help="Previous GitHub username (required for scan; 1-39 ASCII letters/digits or interior hyphens)")
    p.add_argument("--new", help="Current GitHub username (required for scan; for reporting only)")
    p.add_argument("--repo", action="append", help="Local checkout root (default: current directory); repeat for additional checkouts")
    p.add_argument("--fail-on", choices=RISKS, default="review", help="Exit 1 for findings at this risk level or higher (default: review); all findings remain visible")
    p.add_argument("--strict", action="store_true", help="Exit 2 if potentially relevant input could not be inspected")
    p.add_argument("--format",choices=("text","json"),default="text")
    p.add_argument("--color",choices=("auto","always","never"),default="auto", help="Terminal colors (default: auto; JSON is always plain)")
    p.add_argument("--bug-report", action="store_true", help="Print safe local version/OS diagnostics and the issue link; no scan or upload")
    args = p.parse_args(argv)
    if args.bug_report:
        if args.old is not None or args.new is not None or args.repo or args.strict or args.fail_on != "review":
            p.error("do not combine diagnostic mode with scan arguments")
        return bug_report(args.format)
    if not all(x is not None and re.fullmatch(NAME, x, re.ASCII) for x in (args.old,args.new)) or args.old.lower() == args.new.lower():
        p.error("provide two different GitHub usernames (1-39 ASCII letters/digits or interior hyphens)")
    selected = args.repo or ["."]
    if len(selected)>20:
        p.error("select up to 20 repositories per run")
    d = Detector(args.old)
    repos = [audit(path,i,d) for i,path in enumerate(selected,1)]
    failing_risks = RISKS[:RISKS.index(args.fail_on)+1]
    matches_threshold = any(f["risk"] in failing_risks for r in repos for f in r["findings"])
    status = 2 if any(r["errors"] or (args.strict and r["coverage_incomplete"]) for r in repos) else int(matches_threshold)
    report = dict(version=VERSION,schema_version=2, old=args.old,new=args.new,repositories=repos,strict=args.strict,exit_status=status,fail_on=args.fail_on)
    if args.format == "json":
        print(json.dumps(report,indent=2,ensure_ascii=True))
    else:
        enabled = color_enabled(args.color)
        def paint(content, tone):
            return f"\x1b[{PALETTE[tone]}m{content}\x1b[0m" if enabled else content
        print(paint(f"RenameRadar {VERSION} | {args.old} -> {args.new}", "heading"))
        for repo in repos:
            print(paint(f"Repo {repo['repository']}: {repo['scanned_files']} text files scanned; {len(repo['findings'])} findings.", "heading"))
            counts = collections.Counter(f["risk"] for f in repo["findings"])
            print("  " + " | ".join(paint(f"{r}: {counts[r]}", r) for r in RISKS))
            for f in sorted(repo["findings"],key=lambda f:RISKS.index(f["risk"])):
                # ASCII-escaped filenames prevent terminal control-character injection.
                label = paint(f"[{f['risk']}/{f['category']}]",f["risk"])
                print(f"  {json.dumps(f['path'])}:{f['line']} {label} {f['suggestion']}")
            if repo["skipped"]:
                print(paint("  Skipped:","muted"),json.dumps(repo["skipped"],sort_keys=True))
            if repo["uncertain_skips"]:
                print(paint("  Coverage incomplete:","identity"),json.dumps(repo["uncertain_skips"],sort_keys=True))
            if repo["errors"]:
                print(paint("  Incomplete:","broken"),", ".join(repo["errors"]))
                for error in repo["errors"]:
                    if error in ERROR_HINTS:
                        print("  Next step:", ERROR_HINTS[error])
        print(f"Failure threshold: {args.fail_on} or higher")
        print(paint(f"Exit status: {status}" + (" (strict)" if args.strict else ""), "broken" if status == 2 else "identity" if status == 1 else "heading"))
    return status

if __name__ == "__main__":
    raise SystemExit(main())
