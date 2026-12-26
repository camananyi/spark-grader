"""Week 5 Extension 1: Fibonacci, whole sequence"""
import ast
import contextlib
import io
import re

from spark_grader import Failure, check, comments, crash_message, run, source, tree

TITLE = "Week 5 Extension 1: Fibonacci, whole sequence"
FILE = "week5_fibonacciextend.py"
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
    """week5_fibonacciextend.py exists"""


@check(exists)
def compiles():
    """week5_fibonacciextend.py has no syntax errors"""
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
def prints_inside_function():
    """prints the terms from inside a function with a loop"""
    fns = [f for f in tree().body if isinstance(f, ast.FunctionDef)]
    if not fns:
        raise Failure("didn't find a function", help="Put the printing inside a function, e.g. def fibonacci(n):")
    if not any(_calls_inside(f, "print") and _has_loop(f) for f in fns):
        raise Failure("no function both loops and prints",
                      help="This version prints every term inside the function, using a loop.")


def _check_terms(n):
    out = _printed([n])
    got = re.findall(r"term\s*(\d+)\s*[:=-]\s*(-?\d+)", out, re.I)
    terms = fib_terms(n)
    if len(got) != n:
        raise Failure(f"for {n} terms, expected {n} lines like \"Term 1: 0\" but found {len(got)}",
                      help="Print one line per term, like: Term 1: 0")
    for k, (num, val) in enumerate(got, start=1):
        if int(num) != k or int(val) != terms[k - 1]:
            raise Failure(f"for {n} terms, line {k} should be \"Term {k}: {terms[k - 1]}\" but was \"Term {num}: {val}\"",
                          help="Term 1 is 0 and term 2 is 1; each term after that adds the two before it.")


@check(runs_without_errors)
def correct_for_8():
    """8 terms prints Term 1: 0 up to Term 8: 13"""
    _check_terms(8)


@check(runs_without_errors)
def correct_for_other_counts():
    """works for other numbers of terms too (1, 2 and 12)"""
    for n in (1, 2, 12):
        _check_terms(n)
