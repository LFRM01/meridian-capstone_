"""Check that the Census API key never reached anything Git would commit.

Loads CENSUS_API_KEY from .env at the repo root, the same way
census_counties.py does, then searches for that exact value in:

1. every file Git would commit now: tracked files plus untracked files
   that .gitignore does not exclude (git ls-files --cached --others
   --exclude-standard), read from the working tree;
2. every file in every commit in the history (all refs and the reflog),
   using git grep with the key passed on stdin, not the command line;
3. every commit message in that history.

Prints file names and commit IDs only. Never prints the key.

Run from anywhere:  .venv/Scripts/python workshop-03/pulls/check_key.py
"""
import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

REPO = Path(__file__).resolve().parents[2]


def git(*args, stdin=None):
    return subprocess.run(
        ["git", "-C", str(REPO), *args],
        input=stdin,
        capture_output=True,
        check=False,
    )


def main():
    load_dotenv(REPO / ".env")
    key = os.environ.get("CENSUS_API_KEY")
    if not key:
        sys.exit("CENSUS_API_KEY is not set in .env")
    needle = key.encode()
    found = False

    # 1. Files Git would commit now (tracked + untracked, not ignored).
    out = git("ls-files", "--cached", "--others", "--exclude-standard", "-z").stdout
    paths = [p for p in out.decode("utf-8").split("\0") if p]
    hits = []
    for rel in paths:
        path = REPO / rel
        if path.is_file() and needle in path.read_bytes():
            hits.append(rel)
    print(f"Working tree: searched {len(paths)} files Git would commit.")
    for rel in hits:
        print(f"  KEY FOUND in file: {rel}")
    found |= bool(hits)

    # 2. File contents in every commit.
    commits = git("rev-list", "--all", "--reflog").stdout.decode().split()
    commits = list(dict.fromkeys(commits))
    history_hits = []
    for sha in commits:
        r = git("grep", "-l", "-F", "-f", "-", sha, stdin=needle + b"\n")
        if r.returncode == 0:
            history_hits.extend(r.stdout.decode().splitlines())  # "sha:path"
        elif r.returncode != 1:
            sys.exit(f"git grep failed on commit {sha}")
    print(f"History: searched file contents in {len(commits)} commits.")
    for hit in history_hits:
        sha, _, rel = hit.partition(":")
        print(f"  KEY FOUND in commit {sha}, file: {rel}")
    found |= bool(history_hits)

    # 3. Commit messages.
    msg_hits = []
    for sha in commits:
        body = git("show", "-s", "--format=%B", sha).stdout
        if needle in body:
            msg_hits.append(sha)
    print(f"History: searched {len(commits)} commit messages.")
    for sha in msg_hits:
        print(f"  KEY FOUND in message of commit {sha}")
    found |= bool(msg_hits)

    print("RESULT: key found (see above)." if found else "RESULT: key not found anywhere.")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
