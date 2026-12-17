#!/usr/bin/env python3
"""Check that README.md still matches apkg-pack and this repository.

    python3 tests/check_readme.py --apkg-pack apkg-pack-0.3.0-rc1.pyz [--online]

- Every option the README gives an apkg-pack command exists in that
  command's --help, and the .pyz named in the README is the version given.
- Every relative link and every repository file named in backticks exists.
- No hand-written counts of packages or builds (they go out of date).
- With --online: every https:// link answers, and the release assets the
  README names are in that release.
"""
import argparse
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
SUBCOMMANDS = ("init", "check", "build", "submit")
# Files and directories of this repository the README names in backticks.
REPO_NAMES = ("manifests/", "overrides/", "runtime-tests/", "gallery/", "review/", "docs/", "tests/",
              "system-packages.toml", "aros-packages.toml", "history.json",
              "index-v3.json", "index-v2.json", "index.json")


def helptext(pyz, *args):
    r = subprocess.run([sys.executable, "-I", str(pyz), *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"{pyz} {' '.join(args)} failed:\n{r.stderr}")
    return r.stdout


def check_commands(text, pyz, problems):
    version = helptext(pyz, "--version").split()[-1]
    helps = {sub: helptext(pyz, sub, "--help") for sub in SUBCOMMANDS}
    named = set(re.findall(r"apkg-pack-([0-9][\w.\-]*?)\.pyz", text))
    for v in named - {version}:
        problems.append(f"README names apkg-pack-{v}.pyz, but the given apkg-pack is {version}")
    seen = 0
    for line in text.splitlines():
        m = re.search(r"apkg-pack-[\w.\-]+\.pyz\s+(\w+)(.*)", line)
        if not m:
            continue
        sub, rest = m.group(1), m.group(2)
        if sub not in helps:
            problems.append(f"unknown apkg-pack command {sub!r}: {line.strip()}")
            continue
        seen += 1
        for opt in re.findall(r"(?<![\w-])(--[a-z][\w-]*)", rest):
            if not re.search(rf"(?<![\w-]){re.escape(opt)}(?![\w-])", helps[sub]):
                problems.append(f"apkg-pack {sub} has no option {opt}: {line.strip()}")
    # Options mentioned in prose, such as `--dry-run`: some command must have them.
    for opt in set(re.findall(r"`(--[a-z][\w-]*)`", text)):
        if not any(re.search(rf"(?<![\w-]){re.escape(opt)}(?![\w-])", h) for h in helps.values()):
            problems.append(f"README mentions {opt}, which no apkg-pack command has")
    for sub, opt in re.findall(r"`(?:apkg-pack )?(\w+) (--[a-z][\w-]*)`", text):
        if sub in helps and opt not in helps[sub]:
            problems.append(f"README mentions `{sub} {opt}`, which apkg-pack {sub} does not have")
    if not seen:
        problems.append("no apkg-pack command found in the README")


def check_local(text, problems):
    for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text):
        if "://" not in target and not (ROOT / target).exists():
            problems.append(f"link to a missing file: {target}")
    for name in REPO_NAMES:
        if f"`{name}" in text and not (ROOT / name).exists():
            problems.append(f"README names `{name}`, which this repository does not have")
    for m in re.finditer(r"\b\d{2,}\s+(?:programs|packages|builds|applications)\b", text):
        problems.append(f"hand-written count, out of date as soon as a package is added: {m.group(0)!r}")


def check_online(text, problems):
    for url in sorted(set(re.findall(r"\((https://[^)\s]+)\)", text))):
        req = urllib.request.Request(url.split("#")[0], method="GET",
                                     headers={"User-Agent": "arospkg-index-readme-check"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                ok = r.status < 400
        except urllib.error.HTTPError as exc:
            ok = False
            print(f"{url}: HTTP {exc.code}", file=sys.stderr)
        except (urllib.error.URLError, TimeoutError) as exc:
            ok = False
            print(f"{url}: {exc}", file=sys.stderr)
        if not ok:
            problems.append(f"link does not answer: {url}")
    for tag in set(re.findall(r"/releases/tag/([\w.\-]+)", text)):
        base = f"https://github.com/tomaszstaniak/arospkg/releases/download/{tag}/"
        for asset in set(re.findall(r"`([\w.\-]+\.(?:pyz|toml)|SHA256SUMS)`", text)):
            if asset.startswith("apkg-pack-") or asset.startswith("example-") or asset == "SHA256SUMS":
                req = urllib.request.Request(base + asset, method="HEAD",
                                             headers={"User-Agent": "arospkg-index-readme-check"})
                try:
                    urllib.request.urlopen(req, timeout=30).close()
                except (urllib.error.URLError, TimeoutError):
                    problems.append(f"release {tag} has no asset {asset}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apkg-pack", required=True, metavar="PYZ", help="the apkg-pack the README names")
    ap.add_argument("--online", action="store_true", help="also check https:// links and release assets")
    a = ap.parse_args()
    text = README.read_text(encoding="utf-8")
    problems = []
    check_commands(text, Path(a.apkg_pack), problems)
    check_local(text, problems)
    if a.online:
        check_online(text, problems)
    for p in problems:
        print(p)
    print(f"README.md: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
