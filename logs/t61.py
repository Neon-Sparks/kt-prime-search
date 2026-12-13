"""T61 (TESTS.md): where the time of a short card hunt goes, against the rate its trial promises.

Run from the repository root with nothing else running on the processor or the card:

    py -3.11 -I logs/t61.py WORK

WORK is a folder outside the repository that takes one results folder per run. The build is
generator/target/release/kt.exe. The lines for people go to logs/t61.log with paths cut out; the figures go to
results/stage2/t61_summary.json.
"""
import json
import os
import re
import statistics
import subprocess
import sys
import time

KT = os.path.join("generator", "target", "release", "kt.exe")
PATH_RE = re.compile(r"[A-Za-z]:[/\\][^ ;,)\"]*")
CASES = [("cyclo-plus", 10000), ("cyclo-plus", 30000), ("proth", 10000), ("proth", 30000), ("roof", 10000)]
SEED = "61"


def clean(text):
    return PATH_RE.sub("<path>", text.rstrip("\r\n"))


def run(args):
    """Exit code, wall seconds, and every output line with its seconds from the start of the command."""
    t0 = time.perf_counter()
    p = subprocess.Popen([KT] + args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace")
    lines = [(time.perf_counter() - t0, line) for line in p.stdout]
    return p.wait(), time.perf_counter() - t0, lines


def record(folder, tag):
    with open(os.path.join(folder, tag + ".json"), encoding="utf-8") as f:
        return json.load(f)


def main():
    work = sys.argv[1]
    log = open(os.path.join("logs", "t61.log"), "a", encoding="utf-8")

    def say(text):
        line = "== %s %s" % (time.strftime("%H:%M:%S", time.gmtime()), text)
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    out = []
    for kind, digits in CASES:
        name = "%s_%d" % (kind, digits)
        base = ["hunt", "record", "--kind", kind, "--digits", str(digits), "--seed", SEED, "--device", "gpu"]
        fa = os.path.join(work, name + "_a")
        code_a, wall_a, lines_a = run(base + ["--max-tests", "1", "--tag", "a", "--results", fa])
        for _, text in lines_a:
            log.write(clean(text) + "\n")
        ra = record(fa, "a")
        batch = ra["device"]["batch"]
        say("%s run A: exit %d, %.1f s, batch %d, trial %s" % (name, code_a, wall_a, batch, ra["device"]["trial"]))
        fb = os.path.join(work, name + "_b")
        code_b, wall_b, lines_b = run(base + ["--batch", str(batch), "--max-tests", str(4 * batch), "--tag", "b",
                                              "--results", fb, "--progress", "json"])
        marks = []
        events = []
        for at, text in lines_b:
            try:
                ev = json.loads(text)
            except ValueError:
                log.write(clean(text) + "\n")
                continue
            if ev.get("event") != "progress":
                events.append((round(at, 2), ev.get("event")))
                log.write("%8.2f %s\n" % (at, clean(json.dumps({k: v for k, v in ev.items() if k not in ("settings",)}))))
            if ev.get("event") == "progress":
                done = ev["tests_first"]
                if not marks or marks[-1][1] != done:
                    marks.append((at, done))
        rb = record(fb, "b")
        # Tests begin when the sieve is done (or read back): the event `sieve_done`.
        first_test_start = next((at for at, name_ in events if name_ == "sieve_done"), None)
        rounds = []
        prev = None
        for at, done in marks:
            if prev is not None and done > prev[1]:
                rounds.append({"tests": done - prev[1], "seconds": at - prev[0]})
            elif prev is None and done > 0:
                rounds.append({"tests": done, "seconds": at - first_test_start if first_test_start is not None else None})
            prev = (at, done)
        timed = [r["seconds"] for r in rounds[1:] if r["seconds"] is not None and r["tests"] == batch]
        median = statistics.median(timed) if timed else None
        rows = dict((int(b), r) for b, r in rb["device"]["trial"])
        promise = batch / rows[batch] if batch in rows else None
        fact = {
            "case": name, "exit_a": code_a, "wall_a": wall_a, "batch_a": batch, "trial_a": ra["device"]["trial"],
            "exit_b": code_b, "wall_b": wall_b, "batch_b": rb["device"]["batch"], "trial_b": rb["device"]["trial"],
            "arith": rb["device"]["arith"], "rounds": rounds, "median_round": median, "promise": promise,
            "ratio": median / promise if median and promise else None,
            "events": events, "sieve_done_at": first_test_start, "sieve_seconds": rb["sieve_seconds"],
            "before_tests_without_sieve": first_test_start - rb["sieve_seconds"] if first_test_start is not None else None,
            "tests": rb["tests_plus"] + rb["tests_minus"], "test_seconds": rb["test_seconds"],
            "total_seconds": rb["total_seconds"], "finds": [t.get("text") or t.get("cert") for t in rb["twins"]],
            "gerbicz_checks": rb["gerbicz_checks"], "gerbicz_failures": rb["gerbicz_failures"],
            "fft_fallbacks": rb["fft_fallbacks"],
        }
        out.append(fact)
        say("%s run B: exit %d, %.1f s, rounds %s, median %s s, promise %s s, before tests without sieve %s s" % (
            name, code_b, wall_b, [round(r["seconds"], 2) if r["seconds"] else None for r in rounds],
            median and round(median, 2), promise and round(promise, 2),
            fact["before_tests_without_sieve"] and round(fact["before_tests_without_sieve"], 1)))
        with open(os.path.join("results", "stage2", "t61_summary.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
