"""T72 (TESTS.md): the background sieve again: a stage taken while the stages run, sieve threads at the lowest priority.

Run from the repository root with the processor and the card otherwise idle:

    py -3.11 -I logs/t72.py WORK [rate] [half] [auto]

WORK is a folder outside the repository. The build is generator/target/release/kt.exe (or KT_NEW where set).
Without a part named, two run: `rate` (step 1 of the method) and `auto` (step 2). `half` is the one more try the
registration allows where prediction 1 or 4 fails: the background sieve on half the hunt's threads. Lines go to
logs/t72.log; figures to results/stage2/t72_summary.json.
"""
import json
import math
import os
import subprocess
import sys
import time

SIZES = [(5000, 40960), (20000, 2048)]
START = 1 << 32
SUMMARY = os.path.join("results", "stage2", "t72_summary.json")
# T71: the survivors of the window at each bound (by log2), and the seconds of the foreground stage that ends there.
T71 = {5000: {32: (1693662, None), 33: (1592846, 2.82), 34: (1500243, 5.13), 35: (1415162, 9.56), 36: (1337436, 21.12),
              37: (1265667, 41.36), 38: (1200060, 79.71), 39: (1139713, 158.29), 40: (1083102, None)},
       20000: {32: (1692296, None), 33: (1591564, 3.03), 34: (1499232, 5.37), 35: (1414789, 13.72), 36: (1336911, 21.03),
               37: (1265619, 56.34)}}
OFF_5000 = 555.85


def checks(digits, f, first_depth, say):
    """Prediction 3 and 5 for one run: counts by bound, the position of every taking by count, stage times."""
    known = T71[digits]
    ok = True
    for s in f["stages"]:
        b = int(round(math.log2(s["to_p"])))
        if s["to_p"] <= first_depth or b not in known:
            continue
        want, fg = known[b]
        same = s["survivors"] == want
        ok = ok and same
        say("   stage to 2^%d: %d survivors, T71 %d (%s); %.2f s on %d threads%s"
            % (b, s["survivors"], want, "equal" if same else "NOT EQUAL", s["seconds"], s["threads"],
               ", %.2f times the foreground stage (%.2f s)" % (s["seconds"] / fg, fg) if fg else ""))
    before = known[int(round(math.log2(first_depth)))][0]
    gone = 0
    for d in f["deeper"]:
        gone += before - d["survivors"] - d["removed_untested"]
        position = d["survivors"] - d["to_test"] + gone
        same = position == d["index"]
        ok = ok and same
        say("   taking at position %d: by count %d (%s)" % (d["index"], position, "equal" if same else "NOT EQUAL"))
        before = d["survivors"]
    return ok


def main():
    work = sys.argv[1]
    parts = sys.argv[2:] or ["rate", "auto"]
    builds = {"new": os.environ.get("KT_NEW") or os.path.abspath(os.path.join("generator", "target", "release", "kt.exe"))}
    log = open(os.path.join("logs", "t72.log"), "a", encoding="utf-8")
    out = json.load(open(SUMMARY, encoding="utf-8")) if os.path.exists(SUMMARY) else {}

    def say(text):
        line = "== %s %s" % (time.strftime("%H:%M:%S", time.gmtime()), text)
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    def keep():
        with open(SUMMARY, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)

    def hunt(build, name, digits, args, stop_after_tests_begin=None):
        """One hunt with its events as they arrive (seconds from the start of the process)."""
        folder = os.path.join(work, "%s_%d" % (name, digits))
        os.makedirs(folder, exist_ok=True)
        cmd = [builds[build], "hunt", "record", "--kind", "twin", "--digits", str(digits), "--seed", "71", "--device", "gpu",
               "--tag", "t", "--results", folder, "--progress", "json"] + args
        t0 = time.time()
        events, stop_at = [], None
        with open(os.path.join(folder, "lines.txt"), "w", encoding="utf-8") as err:
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=err, text=True, encoding="utf-8", errors="replace")
            for line in p.stdout:
                at = time.time() - t0
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                e["at"] = at
                events.append(e)
                if e["event"] == "sieve_done" and stop_after_tests_begin is not None and stop_at is None:
                    stop_at = at + stop_after_tests_begin
                if stop_at is not None and at >= stop_at:
                    with open(os.path.join(folder, "t.control"), "w", encoding="utf-8") as f:
                        f.write("stop")
                    stop_at = float("inf")
            code = p.wait()
        whole = time.time() - t0
        path = os.path.join(folder, "t.json")
        if not os.path.exists(path):
            say("%d digits %s: exit %d, no record" % (digits, name, code))
            return {"exit": code}
        rec = json.load(open(path, encoding="utf-8"))
        proving = sum((s.get("proof_seconds") or 0.0) for s in rec["sessions"])
        testing = rec["test_seconds"] - proving
        first = lambda n: next((e for e in events if e["event"] == n), None)
        done = first("sieve_done")
        deeper = [{k: e.get(k) for k in ("at", "index", "depth", "survivors", "to_test", "removed_untested", "expected_tests_per_find", "stages", "seconds")}
                  for e in events if e["event"] == "sieve_deeper"]
        return {"exit": code, "tests": rec["tests_minus"], "testing_seconds": testing, "rate": rec["tests_minus"] / testing,
                "proof_seconds": proving, "whole_seconds": whole, "before_and_after_tests": whole - rec["test_seconds"],
                "sieve_done_at": done and done["at"], "card_seconds": rec["sessions"][-1].get("card_seconds"),
                "minus_primes": rec["minus_primes"], "checks": rec["gerbicz_checks"], "failed_checks": rec["gerbicz_failures"],
                "twins": ["%s*2^%d+-1" % (t["k"], t["m"]) for t in rec["twins"]], "m": rec["settings"]["m"],
                "depth": rec["depth"], "survivors": rec["survivors"], "expected": rec["expected_tests_per_twin"],
                "depth_at_first_test": done and done["depth"], "expected_at_first_test": done and done["expected_tests_per_find"],
                "stages": rec["sieve_stages"], "deeper": deeper, "order": rec["settings"].get("order"),
                "status": rec["status"], "stopped": (first("stopped") or {}).get("reason")}

    def line(digits, name, f):
        say("%d digits %s: exit %d, %d tests in %.1f s of testing (%.2f tests/s), card %s s, whole run %.1f s (%.1f s outside the tests, "
            "sieve done at %.1f s), %d prime, twins %s, checks %d, failed %d, depth 2^%.2f, %d survivors, %.0f expected tests per twin, %s"
            % (digits, name, f["exit"], f["tests"], f["testing_seconds"], f["rate"], f["card_seconds"], f["whole_seconds"],
               f["before_and_after_tests"], f["sieve_done_at"] or -1, f["minus_primes"], f["twins"], f["checks"], f["failed_checks"],
               math.log2(f["depth"]), f["survivors"], f["expected"], f["status"]))
        for d in f["deeper"]:
            say("   at %.1f s, position %d, a deeper sieve taken: to 2^%.0f (%s stage(s), %.1f s), %d survivors, %d of them still to test (%d removed), %.0f expected"
                % (d["at"], d["index"], math.log2(d["depth"]), d["stages"], d["seconds"], d["survivors"], d["to_test"], d["removed_untested"],
                   d["expected_tests_per_find"]))
        for s in f["stages"]:
            say("   stage %d to 2^%.2f: %.2f s on %d threads, %d removed, %d survivors"
                % (s["from_p"], math.log2(s["to_p"]), s["seconds"], s["threads"], s["removed"], s["survivors"]))

    if "rate" in parts:
        for digits, tests in SIZES:
            fact = out.setdefault(str(digits), {})
            base = ["--depth", str(START), "--max-tests", str(tests)]
            for name, extra in [("off", []), ("on", ["--background-sieve", "on"])]:
                fact[name] = hunt("new", name, digits, base + extra)
                if "rate" in fact[name]:
                    line(digits, name, fact[name])
                    if name == "on":
                        fact["counts_ok"] = checks(digits, fact[name], START, say)
                keep()
            if all("rate" in fact[n] for n in ("off", "on")):
                fact["on_over_off"] = fact["on"]["rate"] / fact["off"]["rate"]
                say("%d digits: on makes %.3f of the tests a second of off" % (digits, fact["on_over_off"]))
            keep()

    if "half" in parts:
        for digits, tests in SIZES:
            fact = out.setdefault(str(digits), {})
            fact["on6"] = hunt("new", "on6", digits, ["--depth", str(START), "--max-tests", str(tests), "--background-sieve", "on", "--sieve-threads", "6"])
            if "rate" in fact["on6"]:
                line(digits, "on, 6 sieve threads", fact["on6"])
                fact["on6_counts_ok"] = checks(digits, fact["on6"], START, say)
                if "rate" in fact.get("off", {}):
                    fact["on6_over_off"] = fact["on6"]["rate"] / fact["off"]["rate"]
                    say("%d digits: on with 6 sieve threads makes %.3f of the tests a second of off" % (digits, fact["on6_over_off"]))
            keep()

    if "auto" in parts:
        f = hunt("new", "auto", 5000, ["--twins", "100", "--background-sieve", "on"], stop_after_tests_begin=720.0)
        out["auto"] = f
        if "rate" in f:
            line(5000, "auto, 12 minutes of tests", f)
            f["counts_ok"] = checks(5000, f, f["depth_at_first_test"], say)
            say("5000 digits auto: %.3f of the rate with the sieve off (%.2f); at the first test depth 2^%.2f and %.0f expected tests per twin; "
                "at the end 2^%.2f and %.0f (%.4f of the first); %d stage(s) taken"
                % (f["rate"] / OFF_5000, OFF_5000, math.log2(f["depth_at_first_test"]), f["expected_at_first_test"], math.log2(f["depth"]),
                   f["expected"], f["expected"] / f["expected_at_first_test"], len(f["deeper"])))
        keep()


if __name__ == "__main__":
    main()
