"""RepoReady: read-only repository readiness checks (Python 3.10+)."""
import argparse
import json
from pathlib import Path

def inspect(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("path must be a directory")
    def present(*names):
        return any((root / n).is_file() for n in names)
    checks = []
    def add(name, ok, advice):
        checks.append({"check": name, "status": "pass" if ok else "review", "advice": "" if ok else advice})
    add("README", present("README.md", "README.rst", "README"), "Document setup, usage and examples.")
    add("License", present("LICENSE", "LICENSE.md", "COPYING"), "Choose a license before inviting reuse.")
    add("Gitignore", present(".gitignore"), "Ignore generated files and local credentials.")
    add("CI configuration", any((root / ".github/workflows").glob("*.y*ml")) or present(".gitlab-ci.yml"), "Add a build/test workflow.")
    add("Tests", any((root / p).is_dir() for p in ("tests", "test", "__tests__")) or present("pytest.ini", "vitest.config.ts"), "Add reproducible tests.")
    if present("package.json"):
        try:
            data = json.loads((root / "package.json").read_text(encoding="utf-8"))
            scripts = data.get("scripts", {}) if isinstance(data, dict) else {}
            add("npm manifest", isinstance(data, dict) and isinstance(scripts, dict), "Fix malformed manifest.")
            add("npm build/test script", isinstance(scripts, dict) and bool(scripts.get("build") or scripts.get("test")), "Add a build or test script.")
        except (OSError, UnicodeError, ValueError):
            add("npm manifest", False, "Repair invalid or unreadable package.json.")
        add("JS lockfile", present("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb"), "Commit the lockfile for reproducible installs.")
    python_deps = ("pyproject.toml", "requirements.txt", "setup.py", "setup.cfg")
    if present(*python_deps):
        add("Python dependency declaration", present(*python_deps), "Declare dependencies explicitly.")
    return checks

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any check needs review")
    args = parser.parse_args(argv)
    try:
        results = inspect(args.path)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for item in results:
            print(f'{item["status"].upper():6} {item["check"]}' + (f' — {item["advice"]}' if item["advice"] else ""))
        print(f'{sum(r["status"] == "pass" for r in results)}/{len(results)} checks passed. Static checks only.')
    return int(args.strict and any(r["status"] == "review" for r in results))

if __name__ == "__main__":
    raise SystemExit(main())
