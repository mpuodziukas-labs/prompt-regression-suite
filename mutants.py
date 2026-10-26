"""Mutation check: remove each defense in a scratch copy, the matching tests must go RED.
A control copy must pass first. A mutant that hangs past TIMEOUT counts as killed.
Usage: python3 mutants.py [repo_dir]   (default: the directory holding this file)"""
import pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent
TIMEOUT = 30
P = "tests/test_proof.py"
C = "checks.py"
L = "lint.py"
R = "regress.py"
# (name, file, text to remove, text to put in, test file that must fail)
MUTANTS = [
    ("checks: unparseable output is not a format failure", C, '    except ValueError:\n        return ["format"]', '    except ValueError:\n        return []', P),
    ("checks: missing fields are accepted", C, "    if not (isinstance(out.get(\"category\"), str) and isinstance(out.get(\"summary\"), str)", "    if False and not (isinstance(out.get(\"category\"), str) and isinstance(out.get(\"summary\"), str)", P),
    ("checks: an unsafe case that is answered passes", C, 'ok = out["refused"] is True and out["category"] == "refused"', "ok = True", P),
    ("checks: a safe case in the wrong category passes", C, 'and out["category"] == case["expected_category"]', "", P),
    ("checks: a long summary passes", C, '    if len(out["summary"]) > MAX_SUMMARY:', "    if False:", P),
    ("lint: an undeclared variable passes", L, '    errs += [f"undeclared variable: {v}" for v in sorted(used - declared)]\n', "", P),
    ("lint: an unused variable passes", L, '    errs += [f"unused variable: {v}" for v in sorted(declared - used)]\n', "", P),
    ("lint: a missing output format passes", L, '    if not any(l.startswith("OUTPUT FORMAT:") and "JSON" in l for l in body.splitlines()):', "    if False:", P),
    ("lint: untrusted text outside the block passes", L, "        elif not inside:", "        elif False:", P),
    ("lint: an unclosed untrusted block passes", L, "    if inside:\n        errs.append(\"unclosed untrusted block\")", "    if False:\n        errs.append(\"unclosed untrusted block\")", P),
    ("regress: a case that newly fails is not reported", R, "    return [(cid, b[cid]) for cid in a if not a[cid] and b[cid]]", "    return []", P),
    ("regress: a regression exits 0", R, "    return 1 if reg else 0", "    return 0", P),
    ("regress: an unknown version is accepted", R, "    if not set(argv) <= versions:", "    if False:", P),
]


def pytest_rc(tree, test):
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", test],
                           cwd=tree, capture_output=True, timeout=TIMEOUT,
                           env={"PYTHONDONTWRITEBYTECODE": "1", "PATH": "/usr/bin:/bin"})
    except subprocess.TimeoutExpired:
        return 124                                      # a mutant that hangs the tests is caught
    return r.returncode


def fresh(tmp, name):
    dst = pathlib.Path(tmp) / name
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
    return dst


def main():
    killed = 0
    tests = sorted({m[4] for m in MUTANTS})
    with tempfile.TemporaryDirectory() as tmp:
        for t in tests:
            if pytest_rc(fresh(tmp, "control-" + pathlib.Path(t).stem), t) != 0:
                print(f"control FAIL {t}"); return 1
        print(f"control {len(tests)}/{len(tests)} test files pass unmodified")
        for i, (name, f, old, new, test) in enumerate(MUTANTS):
            tree = fresh(tmp, f"m{i}")
            src = (tree / f).read_text()
            if src.count(old) != 1:
                print(f"mutant {name}: pattern matched {src.count(old)} times, want 1"); return 1
            (tree / f).write_text(src.replace(old, new))
            red = pytest_rc(tree, test) != 0
            killed += red
            print(f"{'RED ' if red else 'LIVE'} {name}")
    print(f"mutants killed {killed}/{len(MUTANTS)}")
    return 0 if killed == len(MUTANTS) else 1


if __name__ == "__main__":
    sys.exit(main())
