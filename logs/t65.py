"""T65 (TESTS.md): the seconds of the card's trial at the start of a hunt, old build against new.

Run from the repository root with the processor and the card otherwise idle:

    py -3.11 -I logs/t65.py WORK

WORK is a folder outside the repository. The old build is named by the environment variable KT_OLD, the new one is
generator/target/release/kt.exe (or KT_NEW where set). Lines go to logs/t65.log; figures to
results/stage2/t65_summary.json.
"""
import json
import os
import statistics
import subprocess
import sys
import time

CASES = [
    ("gm-norm", ["--kind", "gm-norm", "--digits", "10000", "--seed", "61", "--device", "gpu", "--batch", "32", "--max-tests", "32"]),
    ("cyclo-plus", ["--kind", "cyclo-plus", "--digits", "30000", "--seed", "62378", "--device", "gpu", "--max-tests", "64"]),
]


def main():
    work = sys.argv[1]
    builds = (("old", os.environ["KT_OLD"]), ("new", os.environ.get("KT_NEW") or os.path.abspath(os.path.join("generator", "target", "release", "kt.exe"))))
    log = open(os.path.join("logs", "t65.log"), "a", encoding="utf-8")

    def say(text):
        line = "== %s %s" % (time.strftime("%H:%M:%S", time.gmtime()), text)
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    out = []
    for name, args in CASES:
        fact = {"kind": name, "runs": []}
        for i in range(3):
            for build, exe in builds:
                folder = os.path.join(work, "%s_%s_%d" % (name, build, i))
                cmd = [exe, "hunt", "record"] + args + ["--tag", "t", "--results", folder, "--progress", "json"]
                t0 = time.perf_counter()
                p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
                wall = time.perf_counter() - t0
                events = [json.loads(l) for l in p.stdout.splitlines() if l.startswith("{")]
                start = [e for e in events if e.get("event") == "startup"][-1]
                trial = [e for e in events if e.get("event") == "trial"][-1]
                steps = {s["what"]: s["seconds"] for s in start["steps"]}
                rec = json.load(open(os.path.join(folder, "t.json"), encoding="utf-8"))
                run = {"build": build, "exit": p.returncode, "wall": wall, "startup": start["seconds"], "trial_seconds": steps.get("graphics card trial"),
                       "check_seconds": steps.get("graphics card check"), "rate": trial["tests_per_second"], "rate_source": trial.get("rate_source"),
                       "checks": rec["gerbicz_checks"], "failed": rec["gerbicz_failures"]}
                fact["runs"].append(run)
                say("%s %s run %d: exit %d, wall %.1f s, start-up %.1f s, trial %.1f s, check %.1f s, %.3f tests/s (%s), checks %d, failed %d" % (
                    name, build, i + 1, p.returncode, wall, run["startup"], run["trial_seconds"], run["check_seconds"], run["rate"], run["rate_source"], run["checks"], run["failed"]))
        for b in ("old", "new"):
            rs = [r for r in fact["runs"] if r["build"] == b]
            whole = [r for r in rs if name != "gm-norm" or r["rate_source"] == "measured"]
            fact["median_trial_" + b] = statistics.median(r["trial_seconds"] for r in whole) if whole else None
            fact["median_rate_" + b] = statistics.median(r["rate"] for r in rs)
            fact["counted_" + b] = len(whole)
        if fact["median_trial_old"] and fact["median_trial_new"]:
            fact["new_over_old"] = fact["median_trial_new"] / fact["median_trial_old"]
        say("%s: median trial old %s s (%d runs), new %s s (%d runs), new/old %s; rate old %.3f, new %.3f" % (
            name, fact["median_trial_old"], fact["counted_old"], fact["median_trial_new"], fact["counted_new"], fact.get("new_over_old"),
            fact["median_rate_old"], fact["median_rate_new"]))
        out.append(fact)
        with open(os.path.join("results", "stage2", "t65_summary.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
