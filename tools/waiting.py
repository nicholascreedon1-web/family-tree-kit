#!/usr/bin/env python3
"""List the contributions that need the maintainer. The first command of every run, and most often the only one.

  python3 tools/waiting.py

Needs `gh`, the GitHub command line tool, and an up to date `main`. It does not see the website's form. Exits 0 when it
could look, whether or not anything is waiting, and 2 when it could not."""
import json, os, re, subprocess, sys
import config
B, REPO = config.B, config.load().get("repository")
if not REPO:
    print("family.config.json has no 'repository' yet, so there is nowhere to look. Set it to owner/name.")
    sys.exit(2)


def api(path, jq):
    r = subprocess.run(["gh", "api", "--paginate", f"repos/{REPO}/{path}", "--jq", jq], capture_output=True, text=True)
    if r.returncode:
        print("Could not read GitHub, so it is not known whether anything is waiting:\n" + r.stderr.strip()[:500])
        sys.exit(2)
    return [json.loads(x) for x in r.stdout.splitlines() if x.strip()]


done, records = B + "/data/packets/", ""
for d in sorted(os.listdir(done)):
    if os.path.isfile(f"{done}{d}/record.md"):
        with open(f"{done}{d}/record.md", encoding="utf-8") as f:
            records += f.read()
review, started, back, merge = [], [], [], []
for p in api("pulls?state=open&per_page=100", ".[] | {number, title, draft, sha: .head.sha, branch: .head.ref, user: .user.login}"):
    line = f"#{p['number']} {p['branch']} by {p['user']} at {p['sha']}: {p['title']}"
    if p["draft"] or p["title"].lower().startswith("starting:"):
        started.append(line)
        continue
    if p["sha"] in records:
        merge.append(line)
        continue
    said = [c["body"] or "" for c in api(f"issues/{p['number']}/comments?per_page=100", ".[] | {body}")]
    seen = any(re.search(rf"^Reviewed at commit {p['sha']}\b", b, re.M) for b in said)
    (back if seen else review).append(line)
unfinished = [d for d in sorted(os.listdir(B + "/packets"))
              if os.path.isfile(f"{B}/packets/{d}/packet.json") and not os.path.isfile(f"{done}{d}/record.md")]
for title, rows in (("TO REVIEW", review), ("ON THE TREE, ONLY THE MERGE AND COMMENT ARE MISSING", merge), ("MERGED BUT NOT FINISHED BY AN EARLIER RUN", unfinished),
                    ("Being worked on, leave alone", started), ("Sent back, no change since, leave alone", back)):
    if rows:
        print(f"{title} ({len(rows)})\n" + "\n".join("  " + x for x in rows))
if not (review or merge or unfinished):
    print("Nothing waiting on GitHub.")
