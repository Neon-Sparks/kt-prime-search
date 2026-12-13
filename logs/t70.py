"""T70 (TESTS.md): twin hunts below 5,000 digits on the card and on the processor, and a control at 5,000.

Run from the repository root with the processor and the card otherwise idle:

    py -3.11 -I logs/t70.py WORK

WORK is a folder outside the repository. KT_OLD names the old build; the new one is
generator/target/release/kt.exe (or KT_NEW where set). Lines go to logs/t70.log; figures to
results/stage2/t70_summary.json.
"""
import json
import os
import subprocess
import sys
import time

# (digits, tests, [(name, build, device)])
RUNS = [(2000, 20480, [("cpu", "new", "cpu"), ("gpu", "new", "gpu")]),
        (3000, 20480, [("cpu", "new", "cpu"), ("gpu", "new", "gpu")]),
        (4000, 10240, [("cpu", "new", "cpu"), ("gpu", "new", "gpu")]),
        (4500, 10240, [("cpu", "new", "cpu"), ("gpu", "new", "gpu")]),
        (5000, 10240, [("old", "old", "gpu"), ("new", "new", "gpu")])]


def main():
    work = sys.argv[1]
    builds = {"old": os.environ["KT_OLD"],
              "new": os.environ.get("KT_NEW") or os.path.abspath(os.path.join("generator", "target", "release", "kt.exe"))}
    log = open(os.path.join("logs", "t70.log"), "a", encoding="utf-8")

    def say(text):
        line = "== %s %s" % (time.strftime("%H:%M:%S", time.gmtime()), text)
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    out = []
    for digits, tests, runs in RUNS:
        fact = {"digits": digits, "tests": tests}
        for name, build, device in runs:
            folder = os.path.join(work, "%s_%d" % (name, digits))
            t0 = time.time()
            p = subprocess.run([builds[build], "hunt", "record", "--kind", "twin", "--digits", str(digits), "--seed", "70", "--depth", "1e7",
                                "--max-tests", str(tests), "--device", device, "--tag", "t", "--results", folder],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
            whole = time.time() - t0
            if not os.path.exists(os.path.join(folder, "t.json")):
                say("%d digits %s: exit %d, no record: %s" % (digits, name, p.returncode, (p.stderr or p.stdout).strip().splitlines()[-1:]))
                fact[name] = {"exit": p.returncode}
                continue
            rec = json.load(open(os.path.join(folder, "t.json"), encoding="utf-8"))
            proving = sum((s.get("proof_seconds") or 0.0) for s in rec["sessions"])
            testing = rec["test_seconds"] - proving
            arith = [l.split("size: ", 1)[1] for l in (p.stdout + "\n" + p.stderr).splitlines() if "the card's arithmetic at this size: " in l]
            fact[name] = {"exit": p.returncode, "tests": rec["tests_minus"], "testing_seconds": testing, "rate": rec["tests_minus"] / testing,
                          "proof_seconds": proving, "whole_seconds": whole, "card_seconds": rec["sessions"][-1].get("card_seconds"),
                          "minus_primes": rec["minus_primes"], "checks": rec["gerbicz_checks"], "failed_checks": rec["gerbicz_failures"],
                          "arithmetic": arith[0] if arith else None, "batch": (rec.get("device") or {}).get("batch"),
                          "twins": ["%s*2^%d+-1" % (t["k"], t["m"]) for t in rec["twins"]]}
            f = fact[name]
            say("%d digits %s: exit %d, %d tests in %.1f s of testing (%.1f tests/s), whole run %.1f s, card %s s, %d prime, twins %s, checks %d, failed %d; %s, batch %s" % (
                digits, name, f["exit"], f["tests"], testing, f["rate"], whole, f["card_seconds"], f["minus_primes"], f["twins"], f["checks"],
                f["failed_checks"], f["arithmetic"], f["batch"]))
        a, b = runs[0][0], runs[1][0]
        if "rate" in fact[a] and "rate" in fact[b]:
            fact["second_over_first"] = fact[b]["rate"] / fact[a]["rate"]
            say("%d digits: %s makes %.2f times the tests a second of %s" % (digits, b, fact["second_over_first"], a))
        out.append(fact)
        with open(os.path.join("results", "stage2", "t70_summary.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
