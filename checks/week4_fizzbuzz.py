"""Week 4: FizzBuzz"""
import ast
import re

from spark_grader import Failure, check, comments, crash_message, run, tree

TITLE = "Week 4: FizzBuzz"
FILE = "week4_fizzbuzz.py"
FILLER_COMMENT = re.compile(r"^#\s*(line\s*\d*|code|comment|todo|\d+|stuff|here)?\s*$", re.I)


def expected(n):
    out = []
    for i in range(1, n + 1):
        if i % 15 == 0:
            out.append("FizzBuzz")
        elif i % 3 == 0:
            out.append("Fizz")
        elif i % 5 == 0:
            out.append("Buzz")
        else:
            out.append(str(i))
    return out


def _answers(result, want, both):
    """Compare what the program printed with the expected lines. Returns (lines, problem) or raises Failure."""
    lines = [ln.strip() for ln in result.printed.splitlines() if ln.strip()]
    if len(lines) == 1 and len(want) > 1:
        lines = lines[0].split()  # everything printed on one line
    low = [x.lower() for x in lines]
    wl = [x.lower() for x in want]
    if len(lines) > len(want):
        if low[:len(want)] == wl:
            raise Failure(f"printed {len(lines) - len(want)} extra line(s) after the last number",
                          help="Stop at the number itself: range(1, number + 1)")
        extra = low[:len(lines) - len(want)]
        if extra[-1] in ("0", both.lower()):
            raise Failure("your count starts at 0 instead of 1",
                          help="Start counting at 1: range(1, number + 1)")
        lines = lines[-len(want):]  # allow a title or message before the numbers
    if len(lines) < len(want):
        hint = ("Your loop stops one number early. Go up to the number itself: range(1, number + 1)"
                if len(lines) == len(want) - 1 else "Print one line for every number from 1 up to the number.")
        raise Failure(f"expected {len(want)} line(s) but your program printed {len(lines)}", help=hint)
    return lines


def _check_count(n):
    result = run([n])
    if result.crashed:
        raise crash_message(result, FILE)
    want = expected(n)
    try:
        got = _answers(result, want, "FizzBuzz")
    except Failure as f:
        raise Failure(f"for {n}, {f.rationale}", help=f.help)
    for i, (g, w) in enumerate(zip(got, want)):
        if g.lower() != w.lower():
            hint = "Check the rule for this number."
            if w == "FizzBuzz" and g.lower() in ("fizz", "buzz"):
                hint = "Check for divisible by both 3 and 5 first, before checking 3 or 5 on their own."
            elif w.isdigit():
                hint = "This number isn't divisible by 3 or 5, so print the number itself."
            raise Failure(f"for {n}, line {i + 1} should be {w} but your program printed {g}", help=hint)


@check()
def exists():
    """week4_fizzbuzz.py exists"""


@check(exists)
def compiles():
    """week4_fizzbuzz.py has no syntax errors"""
    try:
        tree()
    except SyntaxError as e:
        raise Failure(f"Python couldn't read your file: line {e.lineno}: {e.msg}",
                      help="Check that line for a missing quote, bracket, or colon.")


@check(compiles)
def uses_for_loop():
    """uses a for loop"""
    if not any(isinstance(n, ast.For) for n in ast.walk(tree())):
        raise Failure("didn't find a for loop", help="Go through the numbers with: for number in range(1, limit + 1):")


@check(compiles)
def runs_without_errors():
    """program runs without any errors"""
    result = run([15])
    if result.crashed:
        raise crash_message(result, FILE)


@check(runs_without_errors)
def correct_up_to_15():
    """counting to 15 prints the right Fizz, Buzz and FizzBuzz"""
    _check_count(15)


@check(runs_without_errors)
def correct_for_other_numbers():
    """works for other numbers too (1, 7 and 31)"""
    for n in (1, 7, 31):
        _check_count(n)


@check(compiles)
def has_comments():
    """has at least 2 meaningful comments"""
    meaningful = [c for c in comments()
                  if not FILLER_COMMENT.match(c) and len(re.findall(r"[A-Za-z]+", c)) >= 3]
    if len(meaningful) < 2:
        raise Failure(f"found {len(meaningful)} meaningful comment(s), expected at least 2",
                      help="Explain what your code does, e.g. # check if the number is divisible by 3")
