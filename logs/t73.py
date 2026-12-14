"""T73 (TESTS.md): the background sieve against the same test order without it; a hunt that takes many stages.

Run from the repository root with the processor and the card otherwise idle:

    py -3.11 -I logs/t73.py WORK [same] [long]

WORK is a folder outside the repository. The build is generator/target/release/kt.exe (or KT_NEW where set).
`same`: 20,000 digits, 8,192 tests from depth 2^32, `--background-sieve order` then `on`. `long`: 5,000 digits from
depth 2^32, `order` for 40,960 tests, then `on` until 30 s after the stage to 2^39 is taken (or 900 s of tests).
Lines go to logs/t73.log; figures to results/stage2/t73_summary.json.
"""
import json
import math
import os
import subprocess
import sys
import time

START = 1 << 32
SUMMARY = os.path.join("results", "stage2", "t73_summary.json")
# T71: the survivors of the window at each bound (by log2), and the seconds of the foreground stage that ends there.
T71 = {5000: {32: (1693662, None), 33: (1592846, 2.82), 34: (1500243, 5.13), 35: (1415162, 9.56), 36: (1337436, 21.12),
              37: (1265667, 41.36), 38: (1200060, 79.71), 39: (1139713, 158.29), 40: (1083102, None)},
       20000: {32: (1692296, None), 33: (1591564, 3.03), 34: (1499232, 5.37), 35: (1414789, 13.72), 36: (1336911, 21.03),
               37: (1265619, 56.34)}}
# T72: the hunt with the automatic depth (2^39) had its sieve done this many seconds after its start.
FOREGROUND_TO_39 = 367.1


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
    parts = sys.argv[2:] or ["same", "long"]
    builds = {"new": os.environ.get("KT_NEW") or os.path.abspath(os.path.join("generator", "target", "release", "kt.exe"))}
    log = open(os.path.join("logs", "t73.log"), "a", encoding="utf-8")
    out = json.load(open(SUMMARY, encoding="utf-8")) if os.path.exists(SUMMARY) else {}

    def say(text):
        line = "== %s %s" % (time.strftime("%H:%M:%S", time.gmtime()), text)
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    def keep():
        with open(SUMMARY, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)

    def hunt(build, name, digits, args, stop_after_tests_begin=None, stop_after_depth=None):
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
                if e["event"] == "sieve_deeper" and stop_after_depth is not None and e["depth"] >= stop_after_depth[0]:
                    stop_at, stop_after_depth = min(stop_at or float("inf"), at + stop_after_depth[1]), None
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

    def idle(f):
        """H7's count: the seconds of testing beyond the card's own, and that per -1 prime."""
        beyond = f["testing_seconds"] - f["card_seconds"]
        return beyond, (beyond / f["minus_primes"] if f["minus_primes"] else None)

    if "same" in parts:
        fact = out.setdefault("20000", {})
        base = ["--depth", str(START), "--max-tests", "8192"]
        for name in ("order", "on"):
            fact[name] = hunt("new", name, 20000, base + ["--background-sieve", name])
            if "rate" in fact[name]:
                line(20000, name, fact[name])
                beyond, each = idle(fact[name])
                fact[name]["beyond_card_seconds"] = beyond
                say("   testing beyond the card's own seconds: %.2f s, %d -1 prime(s)%s"
                    % (beyond, fact[name]["minus_primes"], ", %.2f s each" % each if each is not None else ""))
                if name == "on":
                    fact["counts_ok"] = checks(20000, fact[name], START, say)
            keep()
        if all("rate" in fact[n] for n in ("order", "on")):
            fact["on_over_order"] = fact["on"]["rate"] / fact["order"]["rate"]
            say("20000 digits: on makes %.3f of the tests a second of the same order without the sieve; -1 primes %d against %d"
                % (fact["on_over_order"], fact["on"]["minus_primes"], fact["order"]["minus_primes"]))
        keep()

    if "long" in parts:
        fact = out.setdefault("5000", {})
        fact["order"] = hunt("new", "order", 5000, ["--depth", str(START), "--max-tests", "40960", "--background-sieve", "order"])
        if "rate" in fact["order"]:
            line(5000, "order", fact["order"])
        keep()
        f = hunt("new", "long", 5000, ["--depth", str(START), "--twins", "100", "--background-sieve", "on"],
                 stop_after_tests_begin=900.0, stop_after_depth=(1 << 39, 30.0))
        fact["long"] = f
        if "rate" in f:
            line(5000, "on, to the stage to 2^39", f)
            fact["counts_ok"] = checks(5000, f, START, say)
            if "rate" in fact["order"]:
                fact["long_over_order"] = f["rate"] / fact["order"]["rate"]
                say("5000 digits: the long hunt makes %.3f of the tests a second of the order hunt" % fact["long_over_order"])
            d39 = next((d for d in f["deeper"] if d["depth"] >= 1 << 39), None)
            if d39:
                rate, at39 = f["rate"], T71[5000][39][0]
                here = d39["at"] + d39["to_test"] / rate
                front = FOREGROUND_TO_39 + at39 / rate
                fact["window_clock"] = {"background": here, "foreground": front, "ratio": here / front}
                say("5000 digits: the window's clock with the background sieve from 2^32: %.0f s (%.1f s to the taking to 2^39, then %d "
                    "survivors at %.2f tests/s); sieved to 2^39 before its tests: %.0f s (%.1f s, then %d); ratio %.3f"
                    % (here, d39["at"], d39["to_test"], rate, front, FOREGROUND_TO_39, at39, here / front))
            else:
                say("5000 digits: no taking to 2^39 before the stop")
        keep()


if __name__ == "__main__":
    main()
