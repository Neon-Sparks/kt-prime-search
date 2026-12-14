"""T71 (TESTS.md): the processor sieves the window deeper while the card tests (H6).

Run from the repository root with the processor and the card otherwise idle:

    py -3.11 -I logs/t71.py WORK [rate] [retry] [sieve] [auto]

WORK is a folder outside the repository. KT_OLD names the old build (1.2.0); the new one is
generator/target/release/kt.exe (or KT_NEW where set). Without a part named, three run: `rate` (step 1 of the
method), `sieve` (step 2, from the runs of `rate`) and `auto` (step 3). `retry` is the one more try the registration
allows where prediction 1 fails: the background sieve on 6 threads instead of 12. Lines go to logs/t71.log; figures
to results/stage2/t71_summary.json.
"""
import json
import math
import os
import subprocess
import sys
import time

SIZES = [(5000, 40960), (20000, 2048)]
START = 1 << 32
SUMMARY = os.path.join("results", "stage2", "t71_summary.json")


def main():
    work = sys.argv[1]
    parts = sys.argv[2:] or ["rate", "sieve", "auto"]
    builds = {"old": os.environ["KT_OLD"],
              "new": os.environ.get("KT_NEW") or os.path.abspath(os.path.join("generator", "target", "release", "kt.exe"))}
    log = open(os.path.join("logs", "t71.log"), "a", encoding="utf-8")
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
        deeper = [{k: e.get(k) for k in ("at", "depth", "survivors", "to_test", "removed_untested", "expected_tests_per_find", "stages", "seconds")}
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
            say("   at %.1f s a deeper sieve taken: to 2^%.0f (%s stage(s), %.1f s), %d survivors, %d of them still to test (%d removed), %.0f expected"
                % (d["at"], math.log2(d["depth"]), d["stages"], d["seconds"], d["survivors"], d["to_test"], d["removed_untested"],
                   d["expected_tests_per_find"]))
        for s in f["stages"]:
            say("   stage %d to 2^%.2f: %.2f s on %d threads, %d removed, %d survivors"
                % (s["from_p"], math.log2(s["to_p"]), s["seconds"], s["threads"], s["removed"], s["survivors"]))

    if "rate" in parts:
        for digits, tests in SIZES:
            fact = out.setdefault(str(digits), {})
            base = ["--depth", str(START), "--max-tests", str(tests)]
            for name, build, extra in [("old", "old", []), ("off", "new", []), ("on", "new", ["--background-sieve", "on"])]:
                fact[name] = hunt(build, name, digits, base + extra)
                if "rate" in fact[name]:
                    line(digits, name, fact[name])
                keep()
            if all("rate" in fact[n] for n in ("old", "off", "on")):
                fact["on_over_off"] = fact["on"]["rate"] / fact["off"]["rate"]
                fact["off_over_old"] = fact["off"]["rate"] / fact["old"]["rate"]
                fact["start_on_minus_off"] = fact["on"]["sieve_done_at"] - fact["off"]["sieve_done_at"]
                say("%d digits: on makes %.3f of the tests a second of off; off makes %.3f of old; the sieve is done %.2f s later with it on; "
                    "outside the tests: old %.1f s, off %.1f s, on %.1f s"
                    % (digits, fact["on_over_off"], fact["off_over_old"], fact["start_on_minus_off"], fact["old"]["before_and_after_tests"],
                       fact["off"]["before_and_after_tests"], fact["on"]["before_and_after_tests"]))
            keep()

    if "retry" in parts:
        for digits, tests in SIZES:
            fact = out.setdefault(str(digits), {})
            fact["on6"] = hunt("new", "on6", digits, ["--depth", str(START), "--max-tests", str(tests), "--background-sieve", "on", "--sieve-threads", "6"])
            if "rate" in fact["on6"]:
                line(digits, "on, 6 sieve threads", fact["on6"])
                if "rate" in fact.get("off", {}):
                    fact["on6_over_off"] = fact["on6"]["rate"] / fact["off"]["rate"]
                    say("%d digits: on with 6 sieve threads makes %.3f of the tests a second of off" % (digits, fact["on6_over_off"]))
            keep()

    if "sieve" in parts:
        for digits, _ in SIZES:
            fact = out.get(str(digits), {})
            on, off = fact.get("on", {}), fact.get("off", {})
            if "stages" not in on or "stages" not in off:
                say("%d digits: no runs of the part `rate` to take the stages from" % digits)
                continue
            # The foreground sieve straight to each bound a background stage reached: its seconds, survivors and
            # expected tests, from a hunt of 64 tests with the background sieve off.
            fg = {START: {"seconds": off["stages"][0]["seconds"], "survivors": off["stages"][0]["survivors"], "expected": off["expected_at_first_test"],
                          "threads": off["stages"][0]["threads"]}}
            rows = []
            for s in [s for s in on["stages"] if s["to_p"] > START]:
                b = s["to_p"]
                f = hunt("new", "fg%d" % int(math.log2(b)), digits, ["--depth", str(b), "--max-tests", "64"])
                if "stages" not in f:
                    continue
                fg[b] = {"seconds": f["stages"][0]["seconds"], "survivors": f["stages"][0]["survivors"], "expected": f["expected_at_first_test"],
                         "threads": f["stages"][0]["threads"]}
                same_stage = fg[b]["seconds"] - fg[s["from_p"]]["seconds"] if s["from_p"] in fg else None
                formula = (32.0 / math.log2(b)) ** 2
                row = {"to": b, "background_seconds": s["seconds"], "background_threads": s["threads"], "removed": s["removed"],
                       "survivors": s["survivors"], "foreground_survivors": fg[b]["survivors"], "foreground_stage_seconds": same_stage,
                       "foreground_threads": fg[b]["threads"], "expected_ratio": fg[b]["expected"] / fg[START]["expected"], "formula": formula}
                rows.append(row)
                say("%d digits, stage to 2^%.0f: background %.2f s on %d threads, the same stage in the foreground %s s on %d threads (ratio %s); "
                    "survivors %d against %d in the foreground (%s); expected tests per twin %.4f of those at 2^32, formula %.4f"
                    % (digits, math.log2(b), s["seconds"], s["threads"], "%.2f" % same_stage if same_stage is not None else "?", fg[b]["threads"],
                       "%.2f" % (s["seconds"] / same_stage) if same_stage else "?", s["survivors"], fg[b]["survivors"],
                       "equal" if s["survivors"] == fg[b]["survivors"] else "NOT EQUAL", row["expected_ratio"], formula))
            taken = [{"depth": d["depth"], "survivors": d["survivors"], "foreground_survivors": fg.get(d["depth"], {}).get("survivors"),
                      "to_test": d["to_test"], "expected": d["expected_tests_per_find"], "at": d["at"]} for d in on["deeper"]]
            for t in taken:
                say("%d digits, taken at %.1f s: 2^%.0f, %d survivors (foreground %s), %d still to test, %d of the survivors already tested"
                    % (digits, t["at"], math.log2(t["depth"]), t["survivors"], t["foreground_survivors"], t["to_test"], t["survivors"] - t["to_test"]))
            fact["sieve"] = {"stages": rows, "taken": taken}
            keep()

    if "auto" in parts:
        f = hunt("new", "auto", 5000, ["--twins", "100", "--background-sieve", "on"], stop_after_tests_begin=720.0)
        out["auto"] = f
        if "rate" in f:
            line(5000, "auto, 12 minutes of tests", f)
            say("5000 digits auto: at the first test depth 2^%.2f and %.0f expected tests per twin; at the end 2^%.2f and %.0f (%.4f of the first); "
                "%d stage(s) taken"
                % (math.log2(f["depth_at_first_test"]), f["expected_at_first_test"], math.log2(f["depth"]), f["expected"],
                   f["expected"] / f["expected_at_first_test"], len(f["deeper"])))
        keep()


if __name__ == "__main__":
    main()
