"""Run every model once and save its output (text values + plots).
The website then shows these saved results instantly.

Usage:  python generate_outputs.py            (all pages)
        python generate_outputs.py or and xor (only some pages)
"""
import sys

import app

wanted = set(sys.argv[1:])
for page in app.PAGES:
    pid = page["id"]
    if not page["scripts"] or (wanted and pid not in wanted):
        continue
    print(f"Generating: {page['name']} ...", flush=True)
    app.jobs[pid] = {"state": "running", "log": ""}
    app.run_job(pid)
    print(f"  -> {app.jobs[pid]['state']}", flush=True)
print("\nDone. Start the website with: python app.py")
