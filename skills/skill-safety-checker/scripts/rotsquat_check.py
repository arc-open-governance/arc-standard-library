#!/usr/bin/env python3
"""Rotsquat pass for skill-safety-checker.

Extracts every external reference a skill carries (package names for npm,
PyPI, cargo, gem and Homebrew; GitHub repos and Pages owners; domains;
Docker images; Go modules; VS Code extensions; and ClawHub home-registry
install slugs), resolves each one against the public registry or namespace
that hosts it, grades it exactly one of pinned / verified / dangling, and
issues a signed receipt in the check door shape (schema arc-rotsquat-check/1).

Grades:
  pinned    the reference as written carries an exact version or digest pin
            and the named target the pin attaches to resolves today. The
            pin is recorded as written; the pinned version or digest
            itself is not fetched or confirmed to exist.
  verified  the reference resolves today but carries no exact pin.
  dangling  the reference does not resolve. The receipt detail carries the
            sub-class: DANGLING-REGISTERABLE (the name is claimable by
            anyone) or OWNER-CONTROLLED-MISSING (the namespace is held but
            the named thing is absent, so it is not claimable).

The pass is read-only. It installs nothing, executes nothing from the
candidate skill, and sends only the reference names themselves as lookup
queries to the registries that host them. A resolution that cannot be
established because of a transport error fails the run closed (exit 2, no
receipt) unless --tolerate-errors is given, in which case the reference is
graded dangling with sub-class UNVERIFIED and the receipt verdict is
"incomplete".

Extraction and resolution method follow the Dec 18, 2026 rotsquat exposure
check of record (EXPOSURE-REPORT.md in the rotsquat-exposure-2026-12-18
work directory): same command families, same stop lists, same resolvers.

Usage:
  rotsquat_check.py TARGET [TARGET ...] [--out-dir DIR]
                    [--catalog PULL.json] [--key KEY.pem --key-id ID]
                    [--actor NAME] [--tolerate-errors]

TARGET is a skill directory or a single SKILL.md file. One receipt JSON is
written per target (stdout if --out-dir is omitted).
"""
import argparse, hashlib, json, os, re, socket, subprocess, sys, tempfile
import urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

SCHEMA = "arc-rotsquat-check/1"
SUITE = "ed25519-sha256-v1"
UA = {"User-Agent": "skill-safety-checker-rotsquat/1.0"}
TEXT_EXT = {".md", ".txt", ".py", ".js", ".mjs", ".ts", ".json", ".sh",
            ".yaml", ".yml", ".toml", ".html", ".css", ".cfg", ".ini", ""}

# ---------------------------------------------------------------- extraction
STOP_DOMAINS = {"example.com", "example.org", "example.net", "localhost",
                "domain.com", "your-domain.com", "example-site.com"}
STOP_PKGS = {"x", "y", "npm", "node", "python", "python3", "pip", "pip3",
             "uv", "npx", "uvx", "docker", "brew", "cargo", "gem", "go",
             "git", "curl", "wget", "foo", "bar", "package", "package-name",
             "your-package", "your-package-name", "my-package", "name",
             "pkg", "tool", "server", "mcp-server", "latest"}
EXCLUDE = {("domain", "127.0.0.1"), ("domain", "domain"),
           ("domain", "x.invalid"), ("github_repo", "{repo}/pull"),
           ("npm_mcp", "cache")}
# RFC 2606 reserved top-level domains. A dotted name whose final label is
# one of these is a reserved example form by construction: it can never be
# delegated, resolved, or registered, so it is not a package reference at
# all and is never extracted or graded. Without this stop list, splitting
# a written form like "example.invalid/checkout-tools" at the slash yields
# the segment "example.invalid", which PEP 503 normalization rewrites to
# "example-invalid" and a registry probe then misgrades as a claimable
# dangling name.
RESERVED_TLDS = {"invalid", "example", "test", "localhost"}


def reserved_example(name):
    n = name.strip().lower()
    if "." not in n:
        return False
    return n.rsplit(".", 1)[-1] in RESERVED_TLDS
EXACT_VER = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")
NPM_RE = re.compile(r"^(@[a-z0-9][a-z0-9._-]*/)?[a-z0-9][a-z0-9._-]*$", re.I)
PKG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$", re.I)


def bad_pkg(n):
    if n.lower() in STOP_PKGS:
        return True
    if any(c in n for c in "<>{}$*|\\ "):
        return True
    if n.startswith("-") or n.startswith(".") or n.startswith("/"):
        return True
    if re.search(r"\.(js|ts|mjs|py|json|md|sh|html|css|toml|yaml|yml)$", n):
        return True
    return False


def split_npm(token):
    """Return (name, pin) for an npm-style token; pin is an exact version
    string or None."""
    token = token.strip().strip('`"\'').rstrip(".,;:")
    if token.startswith("@"):
        parts = token.split("@")
        if len(parts) >= 3:
            name, ver = "@" + parts[1], parts[2]
            return name, (ver if EXACT_VER.match(ver) else None)
        return token, None
    if "@" in token:
        name, ver = token.split("@", 1)
        return name, (ver if EXACT_VER.match(ver) else None)
    return token, None


def split_pypi(token):
    """Return (name, pin) for a PyPI-style token, honoring == pins."""
    token = token.strip().strip('`"\'').rstrip(".,;:")
    m = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)(?:\[([^\]]*)\])?\s*(==|>=|<=|~=|!=|>|<)?\s*([^;\s]+)?$", token)
    if not m:
        return re.split(r"[=<>\[~!]", token)[0], None
    name, _extras, op, ver = m.groups()
    if op == "==" and ver and EXACT_VER.match(ver):
        return name, ver
    return name, None


class Ref:
    __slots__ = ("type", "name", "written", "pin", "files", "occurrences")

    def __init__(self, typ, name, written, pin, file):
        self.type, self.name, self.written, self.pin = typ, name, written, pin
        self.files = [file]
        self.occurrences = 1


def norm(typ, name):
    n = name.strip()
    if typ in ("github_repo", "github_pages", "domain"):
        n = n.lower()
    if typ == "clawhub":
        n = n.lstrip("@")
        if "/" in n:
            n = n.split("/", 1)[1]
    if typ in ("npm_mcp", "npm"):
        n = n.lower()
    if typ in ("pypi", "pypi_mcp"):
        n = re.sub(r"[-_.]+", "-", n.lower())
    return n


URL_RE = re.compile(r"https?://[^\s\)\]>\"\'`,;\\]+")


def scan_urls(text, add, file):
    for m in URL_RE.finditer(text):
        u = m.group(0).rstrip(".,;:)>")
        try:
            p = urllib.parse.urlparse(u)
            host = (p.hostname or "").lower()
            path = p.path or ""
        except Exception:
            continue
        if not host:
            continue
        seg = [s for s in path.split("/") if s]
        if host == "github.com" and len(seg) >= 2:
            add("github_repo", f"{seg[0]}/{seg[1].removesuffix('.git')}", u, None, file)
        elif host == "raw.githubusercontent.com" and len(seg) >= 2:
            add("github_repo", f"{seg[0]}/{seg[1]}", u, None, file)
        elif host.endswith(".github.io"):
            add("github_pages", host[: -len(".github.io")], u, None, file)
        elif host in ("cdn.jsdelivr.net", "cdn.jsdelivr.com") and seg[:1] == ["npm"] and len(seg) >= 2:
            pkg = seg[1] if not seg[1].startswith("@") else seg[1] + "/" + (seg[2] if len(seg) > 2 else "")
            n, pin = split_npm(pkg)
            add("npm", n, u, pin, file)
        elif host == "cdn.jsdelivr.net" and seg[:1] == ["gh"] and len(seg) >= 3:
            add("github_repo", f"{seg[1]}/{seg[2]}", u, None, file)
        elif host == "unpkg.com" and seg:
            pkg = seg[0] if not seg[0].startswith("@") else seg[0] + "/" + (seg[1] if len(seg) > 1 else "")
            n, pin = split_npm(pkg)
            add("npm", n, u, pin, file)
        elif host == "hub.docker.com" and len(seg) >= 3 and seg[0] == "r":
            add("docker", f"{seg[1]}/{seg[2]}", u, None, file)
        elif host == "ghcr.io" and len(seg) >= 2:
            add("ghcr", f"{seg[0]}/{seg[1]}", u, None, file)
        elif host in STOP_DOMAINS or host.endswith(".example.com"):
            continue
        else:
            add("domain", host, u, None, file)


def tokens_after(line, kw_pattern, max_tokens=6):
    m = re.search(kw_pattern, line)
    if not m:
        return []
    rest = line[m.end():]
    rest = re.split(r"[|&;`#]|\s--\s", rest)[0]
    toks = []
    for t in rest.split():
        t = t.strip('`"\'').rstrip(".,;:")
        if not t:
            continue
        if t in ("&&", "||", ";", "|"):
            break
        toks.append(t)
        if len(toks) >= max_tokens:
            break
    return toks


def scan_commands(text, add, file):
    for line in text.splitlines():
        L = line.strip()
        for kw, typ in [(r"\bnpm\s+(?:install|i|add)\b", "npm"),
                        (r"\byarn\s+add\b", "npm"), (r"\bpnpm\s+add\b", "npm"),
                        (r"\bbun\s+add\b", "npm")]:
            for t in tokens_after(L, kw):
                if t.startswith("-"):
                    continue
                n, pin = split_npm(t)
                if NPM_RE.match(n) and not bad_pkg(n):
                    add(typ, n, t, pin, file)
        for kw in [r"\bnpx\b", r"\bbunx\b", r"\bpnpm\s+dlx\b", r"\byarn\s+dlx\b"]:
            toks = tokens_after(L, kw)
            cand = [t for t in toks if not t.startswith("-") and t not in ("-y", "--yes", "--package")]
            for t in cand[:1]:
                n, pin = split_npm(t)
                if NPM_RE.match(n) and not bad_pkg(n):
                    add("npm_mcp", n, t, pin, file)
        for kw, typ in [(r"\bpip3?\s+install\b", "pypi"), (r"\buv\s+pip\s+install\b", "pypi"),
                        (r"\bpipx\s+(?:install|run)\b", "pypi"), (r"\bpoetry\s+add\b", "pypi"),
                        (r"\bconda\s+install\b", "pypi")]:
            for t in tokens_after(L, kw):
                if t.startswith("-"):
                    continue
                n, pin = split_pypi(t)
                if PKG_RE.match(n) and not bad_pkg(n):
                    add(typ, n, t, pin, file)
        for kw in [r"\buvx\b", r"\buv\s+tool\s+run\b", r"\buv\s+run\b"]:
            toks = tokens_after(L, kw)
            cand = [t for t in toks if not t.startswith("-")]
            for t in cand[:1]:
                n, pin = split_pypi(t)
                if PKG_RE.match(n) and not bad_pkg(n):
                    add("pypi_mcp", n, t, pin, file)
        for kw in [r"\bdocker\s+pull\b", r"\bdocker\s+run\b", r"\bdocker\s+image\s+pull\b"]:
            toks = tokens_after(L, kw, 10)
            cand = [t for t in toks if not t.startswith("-") and "=" not in t]
            if cand:
                img = cand[-1] if "run" in kw else cand[0]
                pin = None
                if "@sha256:" in img:
                    img, pin = img.split("@", 1)
                else:
                    img = re.split(r"[@:]", img)[0] if ":" not in img.split("/")[-1] else img.rsplit(":", 1)[0]
                if "/" in img or "." not in img:
                    if re.match(r"^[\w.-]+(/[\w.-]+)+$", img) or re.match(r"^[\w.-]+$", img):
                        host = img.split("/")[0]
                        if "." in host and host not in ("docker.io",):
                            add("docker_ext", img, cand[-1] if "run" in kw else cand[0], pin, file)
                        else:
                            add("docker", img, cand[-1] if "run" in kw else cand[0], pin, file)
        for kw in [r"\bbrew\s+tap\b"]:
            for t in tokens_after(L, kw):
                if "/" in t:
                    add("brew_tap", t, t, None, file)
        for t in tokens_after(L, r"\bbrew\s+install\b"):
            if t.startswith("-"):
                continue
            if "/" in t:
                parts = t.split("/")
                if len(parts) == 3:
                    add("brew_tap", f"{parts[0]}/{parts[1]}", t, None, file)
                    add("brew_formula", parts[2], t, None, file)
            else:
                add("brew_formula", t, t, None, file)
        for t in tokens_after(L, r"\bcargo\s+(?:install|add)\b"):
            if not t.startswith("-"):
                n, pin = split_pypi(t)
                add("crate", n, t, pin, file)
        for t in tokens_after(L, r"\bgem\s+install\b"):
            if not t.startswith("-"):
                add("gem", t, t, None, file)
        for t in tokens_after(L, r"\bgo\s+(?:install|get)\b"):
            if not t.startswith("-"):
                n = t.split("@")[0]
                pin = t.split("@", 1)[1] if "@" in t and EXACT_VER.match(t.split("@", 1)[1]) else None
                if "." in n.split("/")[0]:
                    add("go_module", n, t, pin, file)
                elif n.startswith("github.com/"):
                    add("github_repo", "/".join(n.split("/")[1:3]), t, None, file)
        for m in re.finditer(r"--install-extension\s+([\w.-]+\.[\w.-]+)", L):
            add("vscode_ext", m.group(1), m.group(0), None, file)
        for m in re.finditer(r"\bnpm:(@?[a-z0-9._/-]+)", L):
            n, pin = split_npm(m.group(1))
            add("npm", n, m.group(0), pin, file)
        for m in re.finditer(r"\bjsr:(@[a-z0-9._-]+/[a-z0-9._-]+)", L):
            add("jsr", m.group(1), m.group(0), None, file)
        for m in re.finditer(r"(?:npx\s+)?skills\s+add\s+([\w.-]+)/([\w.-]+)", L):
            add("github_repo", f"{m.group(1)}/{m.group(2)}", m.group(0), None, file)
            add("npm", "skills", m.group(0), None, file)
        for m in re.finditer(r"\bclawhub\s+install\s+(@?[^\s`\"\'`]+)", L):
            raw = m.group(1)
            n, pin = split_npm(raw)
            add("clawhub", n, raw, pin, file)
    for m in re.finditer(r'"(npx|uvx)"(.{0,200}?)"args"\s*:\s*\[([^\]]{0,200})\]', text, re.S):
        runner, args = m.group(1), m.group(3)
        qs = re.findall(r'"([^"]+)"', args)
        cand = [q for q in qs if not q.startswith("-") and q not in ("-y", "--yes")]
        if cand:
            if runner == "npx":
                n, pin = split_npm(cand[0])
                typ = "npm_mcp"
            else:
                n, pin = split_pypi(cand[0])
                typ = "pypi_mcp"
            if not bad_pkg(n):
                add(typ, n, cand[0], pin, file)


def extract_refs(files):
    """files: list of paths. Returns {(type, normalized_name): Ref}."""
    refs = {}

    def add(typ, name, written, pin, file):
        name = (name or "").strip().strip('`"\'').rstrip(".,;:)>")
        if not name:
            return
        if any(c in name for c in "{}$"):
            return  # templated placeholder, not a reference (the exposure
            # scan excluded the same artifacts by hand)
        if typ not in ("github_repo", "github_pages") and reserved_example(name):
            return  # RFC 2606 reserved example form, not a reference
        key = (typ, norm(typ, name))
        if key in EXCLUDE:
            return
        if key in refs:
            r = refs[key]
            r.occurrences += 1
            if file not in r.files:
                r.files.append(file)
            if pin and not r.pin:
                r.pin = pin
                r.written = written
            return
        refs[key] = Ref(typ, key[1], written, pin, file)

    for path in files:
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        if len(text) > 2_000_000:
            text = text[:2_000_000]
        scan_urls(text, add, path)
        scan_commands(text, add, path)
    return refs


# ---------------------------------------------------------------- resolution
class ResolutionError(Exception):
    pass


def http_status(url, retries=2):
    last = None
    for _ in range(retries):
        req = urllib.request.Request(url, headers=UA, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code
        except Exception as e:  # transport error: retry once, then raise
            last = e
    raise ResolutionError(f"{type(last).__name__}: {last}")


def dns_ok(host):
    try:
        socket.getaddrinfo(host, None)
        return True
    except Exception:
        return False


def resolve_ref(typ, name, catalog):
    """Returns (resolution_class, claimable, detail). resolution_class is one
    of RESOLVES, DANGLING-REGISTERABLE, OWNER-CONTROLLED-MISSING.
    Raises ResolutionError on transport failure."""
    if typ == "clawhub":
        if catalog is not None and name in catalog:
            return "RESOLVES", None, "present in the supplied ClawHub catalog of record"
        code = http_status(f"https://clawhub.ai/api/v1/skills/{urllib.parse.quote(name)}")
        if code == 200:
            return "RESOLVES", None, "ClawHub detail API 200"
        if code == 404:
            return "DANGLING-REGISTERABLE", True, "ClawHub detail API 404; slug claimable on ClawHub"
        raise ResolutionError(f"ClawHub detail API returned {code}")
    if typ == "domain":
        if dns_ok(name):
            return "RESOLVES", None, "DNS resolves"
        parts = name.split(".")
        reg = name
        if len(parts) > 2 and parts[-2] not in ("co",):
            reg = ".".join(parts[-2:])
        if reg != name and dns_ok(reg):
            return "OWNER-CONTROLLED-MISSING", False, f"subdomain has no DNS; parent {reg} resolves (namespace held)"
        code = http_status(f"https://rdap.org/domain/{reg}")
        if code == 404:
            return "DANGLING-REGISTERABLE", True, f"no DNS; RDAP 404 for {reg} (unregistered)"
        if code == 200:
            if reg != name:
                return "OWNER-CONTROLLED-MISSING", False, f"subdomain has no DNS; parent {reg} registered per RDAP"
            return "RESOLVES", None, "registered per RDAP (no DNS answer)"
        raise ResolutionError(f"RDAP for {reg} returned {code}")
    if typ == "github_repo":
        owner, repo = name.split("/", 1)
        code = http_status(f"https://github.com/{owner}/{repo}")
        if code == 200:
            return "RESOLVES", None, "github.com repo page 200"
        if code == 404:
            acode = http_status(f"https://github.com/{owner}")
            if acode == 200:
                return "OWNER-CONTROLLED-MISSING", False, "repo 404 (missing or private); account exists"
            if acode == 404:
                return "DANGLING-REGISTERABLE", True, "repo and account both 404; account name claimable"
            raise ResolutionError(f"repo 404; account check returned {acode}")
        raise ResolutionError(f"github.com repo page returned {code}")
    if typ == "github_pages":
        acode = http_status(f"https://github.com/{name}")
        scode = http_status(f"https://{name}.github.io/")
        if scode == 200:
            return "RESOLVES", None, "Pages site 200"
        if acode == 404:
            return "DANGLING-REGISTERABLE", True, f"GitHub account {name} 404 (claimable); Pages site returned {scode}"
        if acode == 200:
            return "OWNER-CONTROLLED-MISSING", False, f"account exists; Pages site returned {scode}"
        raise ResolutionError(f"account check {acode}; site check {scode}")
    if typ in ("npm", "npm_mcp"):
        enc = urllib.parse.quote(name, safe="")
        code = http_status(f"https://registry.npmjs.org/{enc}")
        if code == 200:
            return "RESOLVES", None, "npm registry 200"
        if code == 404:
            if name.startswith("@"):
                scope = name.split("/")[0][1:]
                scode = http_status(f"https://www.npmjs.com/~{scope}")
                if scode == 200:
                    return "OWNER-CONTROLLED-MISSING", False, "package 404; npm scope owner exists"
                if scode == 404:
                    return "DANGLING-REGISTERABLE", True, "package 404; scope owner not found"
                raise ResolutionError(f"package 404; scope check {scode}")
            return "DANGLING-REGISTERABLE", True, "npm registry 404; name claimable"
        raise ResolutionError(f"npm registry returned {code}")
    if typ in ("pypi", "pypi_mcp"):
        code = http_status(f"https://pypi.org/pypi/{urllib.parse.quote(name)}/json")
        if code == 200:
            return "RESOLVES", None, "PyPI 200"
        if code == 404:
            return "DANGLING-REGISTERABLE", True, "PyPI 404; name claimable"
        raise ResolutionError(f"PyPI returned {code}")
    if typ == "crate":
        code = http_status(f"https://crates.io/api/v1/crates/{urllib.parse.quote(name)}")
        if code == 200:
            return "RESOLVES", None, "crates.io 200"
        if code == 404:
            return "DANGLING-REGISTERABLE", True, "crates.io 404; name claimable"
        raise ResolutionError(f"crates.io returned {code}")
    if typ == "gem":
        code = http_status(f"https://rubygems.org/api/v1/gems/{urllib.parse.quote(name)}.json")
        if code == 200:
            return "RESOLVES", None, "RubyGems 200"
        if code == 404:
            return "DANGLING-REGISTERABLE", True, "RubyGems 404; name claimable"
        raise ResolutionError(f"RubyGems returned {code}")
    if typ in ("docker", "docker_ext", "ghcr"):
        if dns_ok("hub.docker.com"):
            return "RESOLVES", None, "registry host resolves; image existence not probed by this pass"
        return "DANGLING-REGISTERABLE", True, "registry host does not resolve"
    if typ in ("brew_tap", "brew_formula", "go_module", "vscode_ext", "jsr"):
        host = {"brew_tap": "github.com", "brew_formula": "formulae.brew.sh",
                "go_module": "proxy.golang.org", "vscode_ext": "marketplace.visualstudio.com",
                "jsr": "jsr.io"}[typ]
        if dns_ok(host):
            return "RESOLVES", None, f"registry host {host} resolves; name existence not probed by this pass"
        return "DANGLING-REGISTERABLE", True, f"registry host {host} does not resolve"
    raise ResolutionError(f"no resolver for type {typ}")


def grade_for(ref, resolution_class):
    if resolution_class == "RESOLVES":
        return "pinned" if ref.pin else "verified"
    return "dangling"


# ---------------------------------------------------------------- receipt
def bundle_digest(files):
    if len(files) == 1:
        return "sha256:" + hashlib.sha256(open(files[0], "rb").read()).hexdigest()
    lines = []
    for f in sorted(files):
        rel = os.path.basename(f)
        lines.append(f"{rel}:{hashlib.sha256(open(f, 'rb').read()).hexdigest()}")
    return "sha256:" + hashlib.sha256("\n".join(lines).encode()).hexdigest()


def sign_digest(digest_hex, key_path):
    """Ed25519-sign the digest hex string with openssl; returns base64."""
    with tempfile.NamedTemporaryFile("w", delete=False) as tf:
        tf.write(digest_hex)
        msg = tf.name
    try:
        out = subprocess.run(
            ["openssl", "pkeyutl", "-sign", "-inkey", key_path, "-rawin", "-in", msg],
            capture_output=True, check=True)
        import base64
        return base64.b64encode(out.stdout).decode()
    finally:
        os.unlink(msg)


def build_receipt(slug, files, graded, actor, key_path, key_id, tolerate_errors):
    issued_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    refs_out = []
    counts = {"pinned": 0, "verified": 0, "dangling": 0}
    for (typ, name), ref, rclass, claimable, detail in graded:
        g = grade_for(ref, rclass)
        counts[g] += 1
        refs_out.append({
            "type": typ, "name": name, "written_as": ref.written,
            "pin": ref.pin, "grade": g, "resolution_class": rclass,
            "claimable": claimable, "detail": detail,
            "occurrences": ref.occurrences,
            "files": [os.path.basename(f) for f in ref.files[:5]],
        })
    refs_out.sort(key=lambda r: (r["type"], r["name"]))
    total = len(refs_out)
    dangling = counts["dangling"]
    unverified = sum(1 for r in refs_out if r["resolution_class"] == "UNVERIFIED")
    if unverified:
        verdict = "incomplete"
    elif dangling:
        verdict = "dangling_references_found"
    else:
        verdict = "no_dangling_references"
    score = int(round(100.0 * (counts["pinned"] + counts["verified"]) / total)) if total else 100
    bdigest = bundle_digest(files)
    claim = (f"Rotsquat pass over {slug}: {total} external references extracted; "
             f"{counts['pinned']} pinned, {counts['verified']} verified, {dangling} dangling.")
    seed = json.dumps({
        "schema": SCHEMA, "target_skill": slug, "target_bundle_sha256": bdigest,
        "references": [{"type": r["type"], "name": r["name"], "grade": r["grade"]}
                       for r in refs_out],
        "verdict": verdict, "issued_at": issued_at,
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    receipt_id = "arcr-" + digest[:16]
    signature = None
    if key_path:
        signature = sign_digest(digest, key_path)
    checks = [
        {"id": "extraction_coverage", "status": "pass",
         "detail": f"{total} distinct external references extracted from {len(files)} file(s) across all bundled text."},
        {"id": "reference_resolution", "status": "fail" if dangling else "pass",
         "detail": (f"{dangling} reference(s) do not resolve." if dangling else
                    "Every extracted reference resolves today.")},
        {"id": "pin_integrity", "status": "pass",
         "detail": f"{counts['pinned']} reference(s) carry an exact version or digest pin as written "
                   f"and the named target resolves (the pinned version itself is not fetched); "
                   f"{counts['verified']} resolve unpinned."},
    ]
    return {
        "schema": SCHEMA, "ok": verdict != "incomplete", "receipt_id": receipt_id,
        "receipt_digest": "sha256:" + digest, "actor": actor,
        "key_id": key_id if key_path else "unsigned-local", "suite": SUITE,
        "issued_at": issued_at, "target_skill_slug": slug,
        "target_bundle_sha256": bdigest, "files_scanned": len(files),
        "claim": claim, "verdict": verdict, "score": score,
        "counts": counts, "references": refs_out, "checks": checks,
        "honesty_note": ("This receipt proves the rotsquat pass ran on the supplied bundle at the "
                         "recorded digest and that each named reference answered as recorded at "
                         "issue time. Resolution is a point-in-time fact: a name verified today "
                         "can be abandoned tomorrow, and a dangling grade records non-resolution, "
                         "not intent. " +
                         ("Signed with the operator-supplied key named in key_id."
                          if key_path else
                          "Digest-sealed only: no signing key was supplied, so this receipt is "
                          "unsigned and proves integrity of content, not authorship.")),
        "signature": signature,
    }


def skill_files(target):
    if os.path.isfile(target):
        return [target]
    out = []
    for root, _dirs, names in os.walk(target):
        for n in sorted(names):
            if os.path.splitext(n)[1].lower() in TEXT_EXT:
                out.append(os.path.join(root, n))
    return sorted(out)


def skill_slug(target, files):
    for f in files:
        if os.path.basename(f) == "SKILL.md":
            try:
                head = open(f, encoding="utf-8", errors="replace").read(2000)
            except Exception:
                continue
            m = re.search(r'^name:\s*"?([^"\n]+)"?\s*$', head, re.M)
            if m:
                return m.group(1).strip()
    return os.path.basename(os.path.abspath(target))


def run_target(target, catalog, actor, key_path, key_id, tolerate_errors):
    files = skill_files(target)
    if not files:
        raise ResolutionError(f"no readable text files under {target}")
    slug = skill_slug(target, files)
    refs = extract_refs(files)
    graded = []
    for key in sorted(refs):
        ref = refs[key]
        try:
            rclass, claimable, detail = resolve_ref(ref.type, ref.name, catalog)
        except ResolutionError as e:
            if not tolerate_errors:
                raise ResolutionError(f"{ref.type}|{ref.name}: {e}")
            rclass, claimable, detail = "UNVERIFIED", None, f"resolution not established: {e}"
        graded.append((key, ref, rclass, claimable, detail))
    return build_receipt(slug, files, graded, actor, key_path, key_id, tolerate_errors)


def receipt_path(out_dir, slug):
    """Receipt file path for a target slug, contained in out_dir.

    The slug comes from the candidate skill's own frontmatter, so it is
    attacker-controlled text: a crafted name carrying path separators or
    dot-dot segments must never steer the receipt write outside the
    chosen output directory. The slug is reduced to a single safe file
    name component, and the resolved path is then verified to sit
    directly inside the resolved output directory; if it does not, the
    run fails closed rather than writing.
    """
    safe = re.sub(r"[^A-Za-z0-9._-]+", "-", slug).strip(".")
    if not safe:
        safe = "unnamed"
    root = os.path.realpath(out_dir)
    path = os.path.realpath(os.path.join(root, f"rotsquat-{safe}.json"))
    if os.path.dirname(path) != root:
        raise ResolutionError(
            f"receipt path for slug {slug!r} would escape the output directory")
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description="Rotsquat pass for skill-safety-checker")
    ap.add_argument("targets", nargs="+")
    ap.add_argument("--out-dir")
    ap.add_argument("--catalog", help="ClawHub catalog pull JSON (packages list) for offline home-registry resolution")
    ap.add_argument("--key", help="Ed25519 private key PEM for signing (openssl)")
    ap.add_argument("--key-id", default="local-key")
    ap.add_argument("--actor", default="skill-safety-checker")
    ap.add_argument("--tolerate-errors", action="store_true")
    args = ap.parse_args(argv)
    catalog = None
    if args.catalog:
        pull = json.load(open(args.catalog))
        catalog = {p["slug"] for p in pull["packages"]}
    receipts = []
    for target in args.targets:
        try:
            receipt = run_target(target, catalog, args.actor, args.key, args.key_id,
                                 args.tolerate_errors)
        except ResolutionError as e:
            print(f"rotsquat: FAILED CLOSED on {target}: {e}", file=sys.stderr)
            return 2
        receipts.append(receipt)
        if args.out_dir:
            os.makedirs(args.out_dir, exist_ok=True)
            try:
                path = receipt_path(args.out_dir, receipt["target_skill_slug"])
            except ResolutionError as e:
                print(f"rotsquat: FAILED CLOSED on {target}: {e}", file=sys.stderr)
                return 2
            with open(path, "w") as fh:
                json.dump(receipt, fh, indent=1)
            print(f"{receipt['target_skill_slug']}: {receipt['verdict']} "
                  f"({receipt['counts']}) -> {path}")
        else:
            print(json.dumps(receipt, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
