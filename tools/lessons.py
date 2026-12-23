#!/usr/bin/env python3
"""Prove (or fail to prove) every program of the lessons, and compare the outcome with the text.

Each folder lessons/NAME has a complete package and a cases.json. A case is the package with
the files of cases/CASE laid over it. For each case this checks:

  - the verdict: "proved", or "refused" with exactly the open goals that cases.json lists;
  - what the program prints: "prints" for the proved program, "runs" for an unproved run;
  - every ```console,output=NAME/CASE block in src/: its lines must appear in the output of
    `cargo rattle prove`, followed by what the proved program prints, in order. A `...`
    stands for omitted lines, lines that start with `$ ` are commands and are skipped, and a
    `...` at the end of a line omits its rest.

Usage: tools/lessons.py --rattle DIR [--jobs N] [NAME/CASE...]
DIR is the unpacked Rattle release that lessons/release.json names.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snippets import HERE, SRC, blocks

LESSONS = os.path.join(HERE, "lessons")


def run(args, cwd):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout, p.stdout + p.stderr


def run_case(tool, name, spec, case):
    """Return (problems, output of prove and then of the proved program)."""
    want, bad = spec["cases"][case], []
    with tempfile.TemporaryDirectory() as tmp:
        d = os.path.join(tmp, spec["package"])
        shutil.copytree(os.path.join(LESSONS, name, spec["package"]), d, ignore=shutil.ignore_patterns("target"))
        overlay = os.path.join(LESSONS, name, "cases", case)
        if os.path.isdir(overlay):
            shutil.copytree(overlay, d, dirs_exist_ok=True)
        elif case != spec["package"] and not want.get("remove"):
            bad.append("has no files and removes none, so it is only the package again")
        for path in want.get("remove", []):
            os.remove(os.path.join(d, path))
        code, _, out = run([tool, "prove"], d)
        verdict = "proved" if code == 0 and f"Proved `{spec['package']}`" in out else "refused"
        if verdict != want["expect"]:
            bad.append(f"expected {want['expect']}, got {verdict}:\n{out}")
        goals = re.findall(r"^    goal ([^\s,]+)", out, re.M)
        if want["expect"] == "refused" and goals != want["goals"]:
            bad.append(f"expected the open goals {want['goals']}, got {goals}")
        if "prints" in want and verdict == "proved":
            _, printed, _ = run([os.path.join(d, "target/prove/bin", spec["package"])], d)
            out += "\n" + printed
            if printed != want["prints"]:
                bad.append(f"the proved program printed {printed!r}")
        if "runs" in want:
            _, printed, _ = run([tool, "run"], d)
            if printed != want["runs"]:
                bad.append(f"the unproved program printed {printed!r}")
    return bad, out


def missing_line(body, out):
    """The first line of a console block that isn't in `out`, in order, or None."""
    have, at = [" ".join(l.split()) for l in out.split("\n")], 0
    for line in body.split("\n"):
        want = " ".join(line.split())
        if not want or want == "..." or want.startswith("$ "):
            continue
        cut = want.endswith("...")
        want = want[:-3].rstrip() if cut else want
        while at < len(have) and not (have[at].startswith(want) if cut else have[at] == want):
            at += 1
        if at == len(have):
            return line
        at += 1
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rattle", default=os.environ.get("RATTLE_RELEASE"), help="the unpacked release")
    ap.add_argument("--jobs", type=int, default=min(6, os.cpu_count() or 1))
    ap.add_argument("only", nargs="*")
    a = ap.parse_args()
    if not a.rattle:
        sys.exit("give --rattle DIR, the unpacked release that lessons/release.json names")
    root = os.path.abspath(a.rattle)
    pin = json.load(open(os.path.join(LESSONS, "release.json")))
    if f"commit {pin['commit']}" not in open(os.path.join(root, "VERSION")).read():
        sys.exit(f"{root} is not {pin['tag']} (commit {pin['commit'][:9]})")
    tool = os.path.join(root, "cargo-rattle")
    os.environ["PATH"] = root + os.pathsep + os.environ["PATH"]

    todo = {}
    for name in sorted(os.listdir(LESSONS)):
        path = os.path.join(LESSONS, name, "cases.json")
        if os.path.isfile(path):
            spec = json.load(open(path))
            for extra in set(os.listdir(os.path.join(LESSONS, name, "cases"))) - set(spec["cases"]):
                sys.exit(f"lessons/{name}/cases/{extra} is not in cases.json")
            todo.update({f"{name}/{c}": (name, spec, c) for c in spec["cases"]})
    known = set(todo)
    if a.only:
        todo = {k: todo[k] for k in a.only}

    with ThreadPoolExecutor(a.jobs) as pool:
        done = dict(zip(todo, pool.map(lambda t: run_case(tool, *t), todo.values())))
    failures = 0
    for key, (bad, _) in done.items():
        print("FAIL" if bad else "ok  ", key, *bad)
        failures += bool(bad)

    shown = 0
    for f in sorted(os.listdir(SRC)):
        if not f.endswith(".md"):
            continue
        text = open(os.path.join(SRC, f), encoding="utf-8").read()
        for start, _, _, lang, tags, body in blocks(text):
            key = next((t[7:] for t in tags if t.startswith("output=")), None)
            if lang != "console" or key is None:
                continue
            where = f"src/{f}:{text.count(chr(10), 0, start) + 1}"
            if key not in known:
                print("FAIL", where, "names no case:", key)
                failures += 1
            elif key in done:
                shown += 1
                line = missing_line(body, done[key][1])
                if line is not None:
                    print("FAIL", where, "shows a line that the output lacks:", line.strip())
                    failures += 1
    print(f"cases {len(done)}, output blocks {shown}, failures {failures}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
