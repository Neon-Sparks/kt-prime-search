"""T66 (TESTS.md): what it would cost a twin hunt to prove every single prime it meets.

Run from the repository root with the processor and the card otherwise idle:

    py -3.11 -I logs/t66.py WORK

WORK is a folder outside the repository. The build is generator/target/release/kt.exe (or KT_NEW where set).
Lines go to logs/t66.log; figures to results/stage2/t66_summary.json.
"""
import json
import os
import subprocess
import sys
import time

SIZES = [(3000, 6000), (10000, 2400)]


def main():
    work = sys.argv[1]
    exe = os.environ.get("KT_NEW") or os.path.abspath(os.path.join("generator", "target", "release", "kt.exe"))
    log = open(os.path.join("logs", "t66.log"), "a", encoding="utf-8")

    def say(text):
        line = "== %s %s" % (time.strftime("%H:%M:%S", time.gmtime()), text)
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    def run(args):
        t0 = time.perf_counter()
        p = subprocess.run([exe] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
        return p, time.perf_counter() - t0

    out = []
    for digits, tests in SIZES:
        fact = {"digits": digits}
        folder = os.path.join(work, "riesel_%d" % digits)
        p, wall = run(["hunt", "record", "--kind", "riesel", "--digits", str(digits), "--seed", "66", "--finds", "5", "--device", "cpu",
                       "--tag", "t", "--results", folder, "--progress", "json"])
        rec = json.load(open(os.path.join(folder, "t.json"), encoding="utf-8"))
        ses = rec["sessions"][-1]
        finds = rec["twins"]
        accepted = 0
        for f in finds:
            q, _ = run(["recheck", os.path.join(folder, f["cert"])])
            accepted += int(q.returncode == 0)
        per_proof = ses["proof_seconds"] / len(finds)
        fact["riesel"] = {"exit": p.returncode, "finds": len(finds), "proof_seconds": ses["proof_seconds"], "per_proof": per_proof,
                          "rechecked": accepted, "failed_checks": rec["gerbicz_failures"], "m": rec.get("m"),
                          "largest": "%s*2^%d-1" % (max(finds, key=lambda f: int(f["k"]))["k"], finds[0]["m"])}
        say("riesel %d digits: exit %d, wall %.1f s, %d finds, %.3f s proving (%.3f s each), %d certificates accepted, failed checks %d, largest %s" % (
            digits, p.returncode, wall, len(finds), ses["proof_seconds"], per_proof, accepted, rec["gerbicz_failures"], fact["riesel"]["largest"]))
        # The card's twin hunt begins at 5,000 digits: below that only the processor is measured.
        for device in ("cpu", "gpu") if digits >= 5000 else ("cpu",):
            folder = os.path.join(work, "twin_%d_%s" % (digits, device))
            p, wall = run(["hunt", "record", "--kind", "twin", "--digits", str(digits), "--seed", "66", "--max-tests", str(tests), "--device", device,
                           "--tag", "t", "--results", folder, "--progress", "json"])
            rec = json.load(open(os.path.join(folder, "t.json"), encoding="utf-8"))
            ses = rec["sessions"][-1]
            testing = rec["test_seconds"] - (ses.get("proof_seconds") or 0.0)
            met = rec["minus_primes"] - len(rec["twins"])
            share = met * per_proof / testing if testing > 0 else None
            fact[device] = {"exit": p.returncode, "tests_minus": rec["tests_minus"], "minus_primes": rec["minus_primes"], "twins": len(rec["twins"]),
                            "testing_seconds": testing, "checks": rec["gerbicz_checks"], "failed_checks": rec["gerbicz_failures"],
                            "tests_per_prime": rec["tests_minus"] / rec["minus_primes"] if rec["minus_primes"] else None, "share": share,
                            "twin_found": ["%s*2^%d+-1" % (t["k"], t["m"]) for t in rec["twins"]]}
            say("twin %d digits on %s: exit %d, wall %.1f s, %d tests of K*2^m-1, %d prime (one per %.0f), %d twins %s, %.1f s of testing, checks %d, failed %d; proofs would be %.1f%% of the testing time" % (
                digits, device, p.returncode, wall, rec["tests_minus"], rec["minus_primes"], fact[device]["tests_per_prime"] or 0, len(rec["twins"]),
                fact[device]["twin_found"], testing, rec["gerbicz_checks"], rec["gerbicz_failures"], 100.0 * (share or 0.0)))
        out.append(fact)
        with open(os.path.join("results", "stage2", "t66_summary.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
