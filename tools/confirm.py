#!/usr/bin/env python3
"""Confirm (or correct) who made recently transcribed wishes, then rebuild and publish.

Paste the results box from confirm/index.html on standard input, one wish per line:

    S3E08 | Film Title (2001) | Sam

or confirm everything from an episode as transcribed:

    python3 tools/confirm.py --ok S3E08

or apply replies on the GitHub review issues now instead of waiting for the daily update
(reply "ok", reply with lines like the above, or close the issue to confirm the rest; on release
changes, reply "wrong: Film" to put a film's old status back):

    python3 tools/confirm.py --issues
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import update  # noqa: E402
import wishlib  # noqa: E402
from wishlib import load, save  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--ok", metavar="EPISODE", help="confirm every wish in this episode as transcribed, e.g. S3E08")
ap.add_argument("--issues", action="store_true", help="apply replies on (and the closing of) GitHub review issues, including \"wrong: Film\" on release changes")
ap.add_argument("--no-publish", action="store_true")
a = ap.parse_args()

codes = update.episode_codes()
wishes = load("wishes.json")
undone = update.undo_from_issues(reply=not a.no_publish) if a.issues else 0
if a.ok:
    changed = update.confirm_all(wishes, {codes[a.ok]})
elif a.issues:
    changed = update.confirm_from_issues(wishes, codes)
else:
    changed = update.apply_lines(wishes, codes, sys.stdin)
print(changed, "wishes confirmed")
if a.issues:
    print(undone, "release changes undone")
if changed:
    save("wishes.json", wishes)
    left = update.refresh_confirm_page()
    print(f"confirm page now covers {left} episode(s) with unconfirmed wishes" if left else "all wishes confirmed; confirm page removed")
if changed or undone:
    wishlib.build_all()
    if not a.no_publish:
        update.publish([], [], changed, undone=undone)
# close the review issue for any episode whose wishes are all confirmed (even if this run changed nothing)
if not a.no_publish:
    update.close_confirmed_issues(wishes, codes)
