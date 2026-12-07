#!/usr/bin/env python3
"""Push the local branch to GitHub through the REST API.

The GitHub credential available here is an app user-to-server token (ghu_…):
it can call the API but git over HTTPS/SSH is refused ("Invalid username or
token"). So instead of `git push`, upload the changed files as blobs, build a
tree on top of the remote head, create one commit and move the branch.

Usage: python3 tools/push_via_api.py [owner/repo] [branch]
Defaults to UPdullah895/sts2-arabic and master.
"""
import base64
import json
import os
import subprocess
import sys

REPO = sys.argv[1] if len(sys.argv) > 1 else "UPdullah895/sts2-arabic"
BRANCH = sys.argv[2] if len(sys.argv) > 2 else "master"
CWD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def gh(path, payload=None, method=None):
    args = ["gh", "api", path]
    if method:
        args += ["-X", method]
    if payload is not None:
        args += ["--input", "-"]
        r = subprocess.run(args, input=json.dumps(payload),
                           capture_output=True, text=True, cwd=CWD)
    else:
        r = subprocess.run(args, capture_output=True, text=True, cwd=CWD)
    if r.returncode != 0:
        raise SystemExit(r.stderr.strip()[:400])
    return json.loads(r.stdout) if r.stdout.strip() else {}


def main():
    ref = gh(f"repos/{REPO}/git/ref/heads/{BRANCH}")
    remote_sha = ref["object"]["sha"]
    remote = gh(f"repos/{REPO}/git/commits/{remote_sha}")

    marker = os.path.join(CWD, ".git", "last_pushed")
    base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=CWD, capture_output=True, text=True).stdout.strip()
    if os.path.exists(marker):
        base = open(marker).read().strip()
    diff = subprocess.run(["git", "diff", "--name-status", f"{base}..HEAD"],
                          capture_output=True, text=True, cwd=CWD).stdout.strip()
    if not diff:
        print("nothing to push")
        return

    entries = []
    for line in diff.split("\n"):
        status, path = line.split("\t")[:2]
        if status == "D":
            entries.append({"path": path, "mode": "100644", "type": "blob", "sha": None})
            continue
        full = os.path.join(CWD, path)
        with open(full, "rb") as fh:
            data = fh.read()
        blob = gh(f"repos/{REPO}/git/blobs",
                  {"content": base64.b64encode(data).decode(), "encoding": "base64"}, "POST")
        mode = "100755" if os.access(full, os.X_OK) else "100644"
        entries.append({"path": path, "mode": mode, "type": "blob", "sha": blob["sha"]})

    tree = gh(f"repos/{REPO}/git/trees",
              {"base_tree": remote["tree"]["sha"], "tree": entries}, "POST")
    message = subprocess.run(["git", "log", "--format=%B", f"{base}..HEAD"],
                             capture_output=True, text=True, cwd=CWD).stdout.strip()
    commit = gh(f"repos/{REPO}/git/commits",
                {"message": message, "tree": tree["sha"], "parents": [remote_sha]}, "POST")
    gh(f"repos/{REPO}/git/refs/heads/{BRANCH}", {"sha": commit["sha"]}, "PATCH")

    # keep the local remote-tracking ref in step so git status stays honest
    subprocess.run(["git", "update-ref", f"refs/remotes/origin/{BRANCH}", "HEAD"], cwd=CWD)
    with open(os.path.join(CWD, ".git", "last_pushed"), "w") as fh:
        fh.write(subprocess.run(["git", "rev-parse", "HEAD"], cwd=CWD, capture_output=True, text=True).stdout.strip())
    print(f"pushed {len(entries)} file(s) -> {commit['sha'][:8]}")


if __name__ == "__main__":
    main()
