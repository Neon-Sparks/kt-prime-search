"""T67 (TESTS.md): a twin hunt on the processor and one on the card, each alone and both at once.

Run from the repository root with the processor and the card otherwise idle:

    py -3.11 -I logs/t67.py WORK

WORK is a folder outside the repository. The build is generator/target/release/kt.exe (or KT_NEW where set).
Lines go to logs/t67.log; figures to results/stage2/t67_summary.json.
"""
import json
import os
import subprocess
import sys
import time

SIZES = [5000, 10000, 20000]
ALONE_MINUTES = "1"
BOTH_MINUTES = "3"


def main():
    work = sys.argv[1]
    exe = os.environ.get("KT_NEW") or os.path.abspath(os.path.join("generator", "target", "release", "kt.exe"))
    log = open(os.path.join("logs", "t67.log"), "a", encoding="utf-8")

    def say(text):
        line = "== %s %s" % (time.strftime("%H:%M:%S", time.gmtime()), text)
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    def start(digits, device, minutes, name):
        folder = os.path.join(work, "%s_%d_%s" % (name, digits, device))
        seed = "67" if device == "cpu" else "68"
        p = subprocess.Popen([exe, "hunt", "record", "--kind", "twin", "--digits", str(digits), "--seed", seed, "--depth", "1e7",
                              "--minutes", minutes, "--device", device, "--tag", "t", "--results", folder, "--progress", "json"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return p, folder

    def read(p, folder):
        code = p.wait()
        rec = json.load(open(os.path.join(folder, "t.json"), encoding="utf-8"))
        ses = rec["sessions"][-1]
        testing = rec["test_seconds"] - (ses.get("proof_seconds") or 0.0)
        return {"exit": code, "tests": rec["tests_minus"], "testing_seconds": testing, "rate": rec["tests_minus"] / testing if testing > 0 else None,
                "minus_primes": rec["minus_primes"], "checks": rec["gerbicz_checks"], "failed_checks": rec["gerbicz_failures"],
                "twins": ["%s*2^%d+-1" % (t["k"], t["m"]) for t in rec["twins"]]}

    out = []
    for digits in SIZES:
        fact = {"digits": digits}
        for device in ("cpu", "gpu"):
            fact[device + "_alone"] = read(*start(digits, device, ALONE_MINUTES, "alone"))
        a = start(digits, "cpu", BOTH_MINUTES, "both")
        b = start(digits, "gpu", BOTH_MINUTES, "both")
        fact["cpu_both"] = read(*a)
        fact["gpu_both"] = read(*b)
        for key in ("cpu_alone", "gpu_alone", "cpu_both", "gpu_both"):
            f = fact[key]
            say("%d digits %s: exit %d, %d tests in %.1f s of testing (%.1f tests/s), %d prime, twins %s, checks %d, failed %d" % (
                digits, key, f["exit"], f["tests"], f["testing_seconds"], f["rate"] or 0, f["minus_primes"], f["twins"], f["checks"], f["failed_checks"]))
        best = max(fact["cpu_alone"]["rate"], fact["gpu_alone"]["rate"])
        fact["both_over_best_alone"] = (fact["cpu_both"]["rate"] + fact["gpu_both"]["rate"]) / best
        say("%d digits: both at once make %.2f times the tests of the faster device alone" % (digits, fact["both_over_best_alone"]))
        out.append(fact)
        with open(os.path.join("results", "stage2", "t67_summary.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
