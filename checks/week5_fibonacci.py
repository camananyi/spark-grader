"""Week 5: Fibonacci"""
import ast
import contextlib
import io
import re

from spark_grader import Failure, check, comments, crash_message, run, source, tree

TITLE = "Week 5: Fibonacci"
FILE = "week5_fibonacci.py"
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
    """week5_fibonacci.py exists"""


@check(exists)
def compiles():
    """week5_fibonacci.py has no syntax errors"""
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


def _load():
    """Run the student's file quietly and hand back its functions so we can call them."""
    env = {"__name__": "__main__"}
    b = dict(__builtins__) if isinstance(__builtins__, dict) else dict(vars(__builtins__))
    b["input"] = lambda prompt="": "8"
    env["__builtins__"] = b
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            exec(compile(source(), FILE, "exec"), env)
        except SystemExit:
            pass
    return env


@check(compiles)
def defines_fibonacci():
    """defines fibonacci(n) with a loop and return, and no print inside"""
    fn = _find("fibonacci")
    if fn is None:
        raise Failure("didn't find a function called fibonacci", help="Write it like: def fibonacci(n):")
    if len(fn.args.args) != 1:
        raise Failure(f"fibonacci should take exactly 1 parameter, not {len(fn.args.args)}", help="def fibonacci(n):")
    if not _has_loop(fn):
        raise Failure("fibonacci doesn't use a loop", help="Use a for loop to build up the sequence one term at a time.")
    if not any(isinstance(n, ast.Return) and n.value is not None for n in ast.walk(fn)):
        raise Failure("fibonacci doesn't return anything", help="End the function with return and the term you calculated.")
    if _calls_inside(fn, "print"):
        raise Failure("fibonacci prints inside the function", help="Return the term instead, and print it outside the function.")


@check(defines_fibonacci, runs_without_errors)
def fibonacci_correct():
    """fibonacci(n) returns the right term (term 1 is 0, term 2 is 1)"""
    terms = fib_terms(20)
    fn = _load().get("fibonacci")
    for n in list(range(1, 11)) + [20]:
        try:
            value = fn(n)
        except Exception as e:
            raise Failure(f"fibonacci({n}) crashed: {type(e).__name__}: {e}",
                          help=f"Try calling fibonacci({n}) yourself and read the error.")
        want = terms[n - 1]
        if value != want:
            hint = "Check how your loop builds each term from the two before it."
            if n < 20 and value == terms[n]:
                hint = "You're one term ahead. Term 1 is 0 and term 2 is 1, so fibonacci(1) should return 0."
            elif n > 1 and value == terms[n - 2]:
                hint = "You're one term behind. Check how many times your loop runs."
            raise Failure(f"fibonacci({n}) returned {value!r}, expected {want}", help=hint)


@check(runs_without_errors)
def prints_readable_result():
    """asks for a term and prints the answer in a sentence"""
    for n, want in [(8, "13"), (1, "0"), (12, "89")]:
        out = _printed([n])
        if want not in re.findall(r"\d+", out):
            raise Failure(f"for term {n}, expected to see {want} in what your program printed",
                          help="Ask with input(), pass the number to fibonacci(), and print what it returns.")
        if len(re.findall(r"[A-Za-z]+", out)) < 3:
            raise Failure("the answer isn't in a readable sentence",
                          help='Print it in a sentence, e.g. print(f"Term {n} of the Fibonacci sequence is: {answer}")')
