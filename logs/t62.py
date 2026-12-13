"""T62 (TESTS.md): the time to prove a prime of gfermat or cyclo-plus, old build against new.

Run from the repository root with nothing else running on the processor:

    py -3.11 -I logs/t62.py WORK

WORK is a folder outside the repository that takes one results folder per run. The new build is
generator/target/release/kt.exe; the old build is named by the environment variable KT_OLD, which is never written
here. Lines go to logs/t62.log with paths cut out; figures to results/stage2/t62_summary.json.
"""
import json
import os
import re
import statistics
import subprocess
import sys
import time

# The new build: a copy named by KT_NEW where set (the working tree moved on before the runs), else the tree's build.
NEW = os.environ.get("KT_NEW") or os.path.abspath(os.path.join("generator", "target", "release", "kt.exe"))
PATH_RE = re.compile(r"[A-Za-z]:[/\\][^ ;,)\"]*")
CASES = [("cyclo-plus", 21088764, 12, 2, False), ("gfermat", 4650, 11, 3, True), ("gfermat", 2558, 11, 3, True)]


def clean(text):
    return PATH_RE.sub("<path>", text.rstrip("\r\n"))


def run(cmd):
    t0 = time.perf_counter()
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    return p.returncode, time.perf_counter() - t0, p.stdout


def main():
    work = sys.argv[1]
    old = os.environ["KT_OLD"]
    log = open(os.path.join("logs", "t62.log"), "a", encoding="utf-8")

    def say(text):
        line = "== %s %s" % (time.strftime("%H:%M:%S", time.gmtime()), text)
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    out = []
    for kind, b, n, times, python in CASES:
        fact = {"kind": kind, "b": b, "n": n, "old": [], "new": [], "witnesses": {}, "recheck": [], "python": {}}
        for i in range(times):
            for build, exe in (("old", old), ("new", NEW)):
                folder = os.path.join(work, "%s_%d_%s_%d" % (kind, b, build, i))
                code, wall, text = run([exe, "prove", "--kind", kind, "--b", str(b), "--n", str(n), "--results", folder])
                verdict = [l for l in text.splitlines() if l.startswith("verdict:")]
                cert = os.path.join(folder, "certs", "prove_%s_%d_%d.cert" % (kind, b, n))
                member = [l for l in open(cert, encoding="utf-8").read().splitlines() if l.startswith("member = ")]
                rc, rwall, rtext = run([NEW, "recheck", cert])
                fact[build].append(wall)
                fact["witnesses"][build] = member[0].split(", a = ")[-1] if member else None
                fact["recheck"].append({"build": build, "exit": rc, "seconds": rwall})
                say("%s b=%d n=%d %s run %d: exit %d, %.2f s, %s; witnesses %s; kt recheck exit %d in %.1f s" % (
                    kind, b, n, build, i + 1, code, wall, clean(verdict[0])[:40] if verdict else "no verdict",
                    fact["witnesses"][build], rc, rwall))
                if python and i == 0:
                    pc, pwall, ptext = run(["py", "-3.11", "-I", os.path.join("software", "recheck_cert.py"), cert])
                    fact["python"][build] = {"exit": pc, "seconds": pwall}
                    say("%s b=%d %s: recheck_cert.py exit %d in %.1f s" % (kind, b, build, pc, pwall))
        fact["median_old"] = statistics.median(fact["old"])
        fact["median_new"] = statistics.median(fact["new"])
        fact["new_over_old"] = fact["median_new"] / fact["median_old"]
        say("%s b=%d: median old %.2f s, new %.2f s, new/old %.2f" % (kind, b, fact["median_old"], fact["median_new"], fact["new_over_old"]))
        out.append(fact)
        with open(os.path.join("results", "stage2", "t62_summary.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
