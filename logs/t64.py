"""T64 (TESTS.md): a roof, gm-norm and gspiral hunt on the card, old build against new: seconds per 32 tests.

Run from the repository root with the processor and the card otherwise idle:

    py -3.11 -I logs/t64.py WORK

WORK is a folder outside the repository. The old build is named by the environment variable KT_OLD, the new one
is generator/target/release/kt.exe (or KT_NEW where set). Lines go to logs/t64.log with paths cut out; figures to
results/stage2/t64_summary.json.
"""
import json
import os
import re
import statistics
import subprocess
import sys
import time

PATH_RE = re.compile(r"[A-Za-z]:[/\\][^ ;,)\"]*")


def main():
    work = sys.argv[1]
    builds = (("old", os.environ["KT_OLD"]), ("new", os.environ.get("KT_NEW") or os.path.abspath(os.path.join("generator", "target", "release", "kt.exe"))))
    log = open(os.path.join("logs", "t64.log"), "a", encoding="utf-8")

    def say(text):
        line = "== %s %s" % (time.strftime("%H:%M:%S", time.gmtime()), PATH_RE.sub("<path>", text))
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    out = []
    for kind in ("roof", "gm-norm", "gspiral"):
        fact = {"kind": kind, "old": [], "new": [], "promise": {"old": [], "new": []}, "primes": {"old": [], "new": []}, "runs": []}
        for i in range(3):
            for build, exe in builds:
                folder = os.path.join(work, "%s_%s_%d" % (kind, build, i))
                cmd = [exe, "hunt", "record", "--kind", kind, "--digits", "10000", "--seed", "61", "--device", "gpu", "--batch", "32",
                       "--max-tests", "128", "--tag", "t", "--results", folder, "--progress", "json"]
                t0 = time.perf_counter()
                p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
                wall = time.perf_counter() - t0
                events = [json.loads(l) for l in p.stdout.splitlines() if l.startswith("{")]
                trial = [e for e in events if e.get("event") == "trial"]
                rate = trial[-1]["tests_per_second"] if trial else None
                rec = json.load(open(os.path.join(folder, "t.json"), encoding="utf-8"))
                tests = rec["tests_plus"] + rec["tests_minus"]
                per_call = rec["test_seconds"] / (tests / 32.0) if tests else None
                card = rec["sessions"][-1].get("card_seconds")
                card_per = card / (tests / 32.0) if card is not None and tests else None
                found = sorted(str(f.get("k") or f.get("c") or f) for f in rec.get("twins", []))
                run = {"build": build, "exit": p.returncode, "wall": wall, "tests": tests, "test_seconds": rec["test_seconds"],
                       "per_call": per_call, "card_per_call": card_per, "trial_rate": rate, "promise": 32.0 / rate if rate else None, "checks": rec["gerbicz_checks"],
                       "failed": rec["gerbicz_failures"], "found": found, "session": {k: v for k, v in rec["sessions"][-1].items() if not isinstance(v, (list, dict))}}
                fact["runs"].append(run)
                fact[build].append(per_call)
                fact["promise"][build].append(run["promise"])
                fact["primes"][build].append(found)
                say("%s %s run %d: exit %d, wall %.1f s, %d tests, %.2f s per 32 (card %s), trial %.3f tests/s (promise %.2f s), checks %d, failed %d, found %s" % (
                    kind, build, i + 1, p.returncode, wall, tests, per_call, "%.2f s" % card_per if card_per is not None else "none", rate or 0.0, run["promise"] or 0.0, rec["gerbicz_checks"], rec["gerbicz_failures"], found))
        for b in ("old", "new"):
            fact["median_" + b] = statistics.median(fact[b])
            fact["median_promise_" + b] = statistics.median(fact["promise"][b])
        fact["new_over_old"] = fact["median_new"] / fact["median_old"]
        say("%s: median per call old %.2f s, new %.2f s, new/old %.2f; new against its promise %.2f" % (
            kind, fact["median_old"], fact["median_new"], fact["new_over_old"], fact["median_new"] / fact["median_promise_new"]))
        out.append(fact)
        with open(os.path.join("results", "stage2", "t64_summary.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
