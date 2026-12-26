"""Week 5 Extension 2: Fibonacci on one line"""
import ast
import contextlib
import io
import re

from spark_grader import Failure, check, comments, crash_message, run, source, tree

TITLE = "Week 5 Extension 2: Fibonacci on one line"
FILE = "week5_fibonacciextend2.py"
FILLER_COMMENT = re.compile(r"^#\s*(line\s*\d*|code|comment|todo|\d+|stuff|here)?\s*$", re.I)


def fib_terms(n):
    """The first n terms, where term 1 is 0 and term 2 is 1."""
    terms, a, b = [], 0, 1
    for _ in range(n):
        terms.append(a)
        a, b = b, a + b
    return terms


def _find(name):
    return next((f for f in tree().body if isinstance(f, ast.FunctionDef) and f.name == name), None)


def _calls_inside(fn, name):
    return any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == name for n in ast.walk(fn))


def _has_loop(fn):
    return any(isinstance(n, (ast.For, ast.While)) for n in ast.walk(fn) if n is not fn)


def _printed(inputs):
    result = run(inputs)
    if result.crashed:
        raise crash_message(result, FILE)
    return result.printed


@check()
def exists():
    """week5_fibonacciextend2.py exists"""


@check(exists)
def compiles():
    """week5_fibonacciextend2.py has no syntax errors"""
    try:
        tree()
    except SyntaxError as e:
        raise Failure(f"Python couldn't read your file: line {e.lineno}: {e.msg}",
                      help="Check that line for a missing quote, bracket, or colon.")


@check(compiles)
def runs_without_errors():
    """program runs without any errors"""
    _printed([8])


@check(compiles)
def has_comments():
    """has at least 3 comments explaining the code"""
    meaningful = [c for c in comments()
                  if not FILLER_COMMENT.match(c) and len(re.findall(r"[A-Za-z]+", c)) >= 3]
    if len(meaningful) < 3:
        raise Failure(f"found {len(meaningful)} meaningful comment(s), expected at least 3",
                      help="Explain each part, e.g. # add the two previous terms to get the next one")


@check(compiles)
def defines_print_sequence():
    """defines print_sequence(n)"""
    fn = _find("print_sequence")
    if fn is None:
        raise Failure("didn't find a function called print_sequence", help="Write it like: def print_sequence(n):")
    if not fn.args.args:
        raise Failure("print_sequence has no parameter", help="def print_sequence(n):")


def _line(n):
    lines = [ln.strip() for ln in _printed([n]).splitlines() if ln.strip()]
    if not lines:
        raise Failure(f"for {n} terms, your program didn't print anything", help="Call print_sequence() with the number the user typed.")
    return lines[-1]


def _check_line(n):
    line = _line(n)
    want = ", ".join(str(t) for t in fib_terms(n))
    if want not in line:
        got = ", ".join(re.findall(r"-?\d+", line))
        raise Failure(f"for {n} terms, expected {want} but your program printed {got or line}",
                      help="Print every term from 1 to n, separated by a comma and a space.")


@check(defines_print_sequence, runs_without_errors)
def correct_for_8():
    """8 terms prints 0, 1, 1, 2, 3, 5, 8, 13 on one line"""
    _check_line(8)


@check(correct_for_8)
def no_trailing_comma():
    """doesn't put a comma after the last term"""
    for n in (8, 3):
        if _line(n).rstrip().endswith(","):
            raise Failure(f"for {n} terms, the line ends with a comma",
                          help="Use end=\", \" for every term except the last one, or build the text first and print it once.")


@check(correct_for_8)
def correct_for_other_counts():
    """works for other numbers of terms too (1, 2 and 12)"""
    for n in (1, 2, 12):
        _check_line(n)
