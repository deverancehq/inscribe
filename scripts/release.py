"""Open the next release pull request, as you.

Run on develop: first the version bump into develop, then, once merged, develop into main.
"""
import datetime
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(*args):
    return subprocess.run(args, cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def next_version(current, subjects):
    major, minor, patch = (int(x) for x in current.split("."))
    kinds = [m.groups() for s in subjects if (m := re.match(r"(\w+)(?:\([^)]*\))?(!)?:", s))]
    if any(bang for _, bang in kinds) and major:
        return f"{major + 1}.0.0"
    if any(kind == "feat" or bang for kind, bang in kinds):
        return f"{major}.{minor + 1}.0"
    if any(kind in ("fix", "perf") for kind, _ in kinds):
        return f"{major}.{minor}.{patch + 1}"
    return None


assert next_version("0.1.0", ["fix: a"]) == "0.1.1"
assert next_version("0.1.1", ["feat(mono)!: a", "docs: b"]) == "0.2.0"
assert next_version("1.2.3", ["feat!: a"]) == "2.0.0"
assert next_version("0.1.0", ["docs: a"]) is None


def main():
    if run("git", "status", "--porcelain") or run("git", "branch", "--show-current") != "develop":
        raise SystemExit("run this on a clean develop")
    run("git", "pull", "--ff-only", "--tags")
    current = (ROOT / "version.txt").read_text().strip()
    if not run("git", "tag", "--list", f"v{current}"):  # bumped, not yet released
        print(run("gh", "pr", "create", "--base", "main", "--head", "develop",
                  "--title", f"chore(release): {current}", "--body", f"Release {current}."))
        return
    subjects = run("git", "log", f"v{current}..HEAD", "--format=%s").splitlines()
    version = next_version(current, subjects)
    if not version:
        raise SystemExit("nothing to release: no feat, fix or perf commits")
    notes = "\n".join(f"- {s}" for s in subjects if re.match(r"(feat|fix|perf)\b", s))
    log = (ROOT / "CHANGELOG.md").read_text()
    entry = f"## {version} ({datetime.date.today()})\n\n{notes}\n\n"
    (ROOT / "CHANGELOG.md").write_text(log.replace("## ", entry + "## ", 1))
    (ROOT / "version.txt").write_text(version + "\n")
    title = f"chore(release): {version}"
    run("git", "switch", "-c", f"release/{version}")
    run("git", "commit", "-am", title)
    run("git", "push", "-u", "origin", f"release/{version}")
    print(run("gh", "pr", "create", "--base", "develop", "--title", title, "--body", notes))
    run("git", "switch", "develop")


if __name__ == "__main__":
    main()
