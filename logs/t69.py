"""T69 (TESTS.md): card hunts for twins with the old and the new table, at twelve sizes.

Run from the repository root with the processor and the card otherwise idle:

    py -3.11 -I logs/t69.py WORK

WORK is a folder outside the repository. KT_OLD names the old build; the new one is
generator/target/release/kt.exe (or KT_NEW where set). Lines go to logs/t69.log; figures to
results/stage2/t69_summary.json.
"""
import json
import os
import subprocess
import sys
import time

SIZES = [(5000, 3072), (6000, 3072), (7000, 3072), (8500, 2048), (10000, 3072), (14000, 1024), (20000, 512), (28000, 512),
         (50000, 128), (56000, 256), (110000, 64), (220000, 32)]


def main():
    work = sys.argv[1]
    builds = {"old": os.environ["KT_OLD"],
              "new": os.environ.get("KT_NEW") or os.path.abspath(os.path.join("generator", "target", "release", "kt.exe"))}
    log = open(os.path.join("logs", "t69.log"), "a", encoding="utf-8")

    def say(text):
        line = "== %s %s" % (time.strftime("%H:%M:%S", time.gmtime()), text)
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    out = []
    for digits, tests in SIZES:
        fact = {"digits": digits, "tests": tests}
        for name in ("old", "new"):
            folder = os.path.join(work, "%s_%d" % (name, digits))
            p = subprocess.run([builds[name], "hunt", "record", "--kind", "twin", "--digits", str(digits), "--seed", "69", "--depth", "1e7",
                                "--max-tests", str(tests), "--device", "gpu", "--tag", "t", "--results", folder],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
            rec = json.load(open(os.path.join(folder, "t.json"), encoding="utf-8"))
            ses = rec["sessions"][-1]
            testing = rec["test_seconds"] - (ses.get("proof_seconds") or 0.0)
            arith = [l.split("size: ", 1)[1] for l in (p.stdout + "\n" + p.stderr).splitlines() if "the card's arithmetic at this size: " in l]
            fact[name] = {"exit": p.returncode, "tests": rec["tests_minus"], "testing_seconds": testing, "rate": rec["tests_minus"] / testing,
                          "card_seconds": ses.get("card_seconds"), "minus_primes": rec["minus_primes"], "checks": rec["gerbicz_checks"],
                          "failed_checks": rec["gerbicz_failures"], "arithmetic": arith[0] if arith else None,
                          "twins": ["%s*2^%d+-1" % (t["k"], t["m"]) for t in rec["twins"]]}
            f = fact[name]
            say("%d digits %s: exit %d, %d tests in %.1f s of testing (%.2f tests/s), %d prime, twins %s, checks %d, failed %d; %s" % (
                digits, name, f["exit"], f["tests"], testing, f["rate"], f["minus_primes"], f["twins"], f["checks"], f["failed_checks"], f["arithmetic"]))
        fact["new_over_old"] = fact["new"]["rate"] / fact["old"]["rate"]
        say("%d digits: the new build makes %.2f times the old build's tests a second" % (digits, fact["new_over_old"]))
        out.append(fact)
        with open(os.path.join("results", "stage2", "t69_summary.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
