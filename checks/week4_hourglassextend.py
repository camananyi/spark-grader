"""Week 4 Extension: Hourglass with no nested loops"""
import ast
import re

from spark_grader import Failure, check, comments, crash_message, run, tree

TITLE = "Week 4 Extension: Hourglass without nested loops"
FILE = "week4_hourglassextend.py"
FILLER_COMMENT = re.compile(r"^#\s*(line\s*\d*|code|comment|todo|\d+|stuff|here)?\s*$", re.I)


def expected(size):
    rows = list(range(size, 0, -1)) + list(range(2, size + 1))
    return [" " * (size - k) + " ".join("#" * k) for k in rows]


def _loops(t):
    return [n for n in ast.walk(t) if isinstance(n, (ast.For, ast.While))]


def _nested(t):
    """Loops that sit inside another loop."""
    inner = []
    for outer in _loops(t):
        for n in ast.walk(outer):
            if n is not outer and isinstance(n, (ast.For, ast.While)):
                inner.append(n)
    return inner


def _check_size(size):
    result = run([size])
    if result.crashed:
        raise crash_message(result, FILE)
    want = expected(size)
    lines = [ln.rstrip() for ln in result.printed.splitlines()]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    if len(lines) > len(want):
        lines = lines[-len(want):] if lines[-len(want):] == want else lines
    for i, w in enumerate(want):
        if i >= len(lines):
            hint = "Print the growing rows from 2 back up to the size."
            if len(lines) == size:
                hint = "You printed the top half only. Add a second loop for the rows that grow from 2 back up to the size."
            raise Failure(f"for size {size}, expected {len(want)} rows but your program printed {len(lines)}", help=hint)
        g = lines[i]
        if g == w:
            continue
        where = f"for size {size}, row {i + 1}"
        if g.replace(" ", "") == w.replace(" ", "") and g.strip() == w.strip():
            raise Failure(f"{where} should start with {len(w) - len(w.lstrip())} space(s) but has {len(g) - len(g.lstrip())}",
                          help="Each row needs (size - number of #) spaces at the start to stay centered.")
        if "##" in g:
            raise Failure(f"{where} has no spaces between the # characters",
                          help='Put a space between each #, e.g. print("# ", end="")')
        if g.count("#") != w.count("#"):
            hint = "Check where each loop starts and stops."
            if i == size and g.strip() == "#":
                hint = "The middle row with one # is printed twice. Start the growing loop at 2, not 1."
            raise Failure(f"{where} should have {w.count('#')} # but has {g.count('#')}", help=hint)
        raise Failure(f'{where} should be "{w}" but your program printed "{g}"',
                      help="Compare your row with the example, including the spaces.")
    if len(lines) > len(want):
        raise Failure(f"for size {size}, your program printed {len(lines) - len(want)} extra row(s)",
                      help="Stop the growing rows when they reach the size.")


@check()
def exists():
    """week4_hourglassextend.py exists"""


@check(exists)
def compiles():
    """week4_hourglassextend.py has no syntax errors"""
    try:
        tree()
    except SyntaxError as e:
        raise Failure(f"Python couldn't read your file: line {e.lineno}: {e.msg}",
                      help="Check that line for a missing quote, bracket, or colon.")


@check(compiles)
def runs_without_errors():
    """program runs without any errors"""
    result = run([7])
    if result.crashed:
        raise crash_message(result, FILE)


@check(runs_without_errors)
def correct_for_7():
    """size 7 draws the hourglass exactly like the example"""
    _check_size(7)


@check(runs_without_errors)
def correct_for_even():
    """an even size (4) draws the hourglass exactly like the example"""
    _check_size(4)


@check(runs_without_errors)
def correct_for_other_sizes():
    """works for other sizes too (1, 2 and 10)"""
    for size in (1, 2, 10):
        _check_size(size)


@check(compiles)
def has_comments():
    """has at least 2 meaningful comments"""
    meaningful = [c for c in comments()
                  if not FILLER_COMMENT.match(c) and len(re.findall(r"[A-Za-z]+", c)) >= 3]
    if len(meaningful) < 2:
        raise Failure(f"found {len(meaningful)} meaningful comment(s), expected at least 2",
                      help="Explain what your code does, e.g. # print the rows that get smaller")


@check(compiles)
def no_nested_loops():
    """has a loop for each half and no loop inside another loop"""
    t = tree()
    if _nested(t):
        raise Failure("found a loop inside another loop",
                      help='Replace the inner loops with multiplication, e.g. " " * spaces')
    if len(_loops(t)) < 2:
        raise Failure(f"found {len(_loops(t))} loop(s), expected one for the top half and one for the bottom half",
                      help="Use one loop for the shrinking rows and another for the growing rows.")
