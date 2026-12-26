"""Week 5: Functions practice (Lesson 9 check)"""
import ast
import contextlib
import io
import re

from spark_grader import Failure, check, crash_message, run, source, tree

TITLE = "Week 5: Functions practice"
FILE = "week5_functions.py"


def _functions():
    return [n for n in tree().body if isinstance(n, ast.FunctionDef)]


def _find(name):
    return next((f for f in _functions() if f.name == name), None)


def _returns_value(fn):
    return any(isinstance(n, ast.Return) and n.value is not None for n in ast.walk(fn))


def _load():
    """Run the student's file quietly and hand back its functions so we can call them."""
    env = {"__name__": "__main__"}
    answers = iter(["Amara", "7", "3", "5", "hello"] * 4)
    builtins_copy = dict(__builtins__) if isinstance(__builtins__, dict) else dict(vars(__builtins__))
    builtins_copy["input"] = lambda prompt="": next(answers)
    env["__builtins__"] = builtins_copy
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            exec(compile(source(), FILE, "exec"), env)
        except SystemExit:
            pass
    return env


def _call(fn_name, *args):
    try:
        return _load()[fn_name](*args)
    except Failure:
        raise
    except Exception as e:
        raise Failure(f"calling {fn_name}{args!r} crashed: {type(e).__name__}: {e}",
                      help=f"Try calling {fn_name} yourself with these values and read the error.")


def _needs(name, example):
    fn = _find(name)
    if fn is None:
        raise Failure(f"didn't find a function called {name}", help=f"Write it like: def {example}:")
    if not fn.args.args:
        raise Failure(f"{name} has no parameter", help=f"Give it a parameter: def {example}:")
    if not _returns_value(fn):
        raise Failure(f"{name} doesn't return anything",
                      help="Use return to send the answer back, instead of printing inside the function.")


@check()
def exists():
    """week5_functions.py exists"""


@check(exists)
def compiles():
    """week5_functions.py has no syntax errors"""
    try:
        tree()
    except SyntaxError as e:
        raise Failure(f"Python couldn't read your file: line {e.lineno}: {e.msg}",
                      help="Check that line for a missing quote, bracket, or colon.")


@check(compiles)
def runs_without_errors():
    """program runs without any errors"""
    result = run(["Amara", "7", "3", "5", "hello"])
    if result.crashed:
        raise crash_message(result, FILE)


@check(runs_without_errors)
def greet_returns_greeting():
    """greet(name) returns a greeting with the name in it"""
    _needs("greet", "greet(name)")
    value = _call("greet", "Zuri")
    if value is None:
        raise Failure("greet('Zuri') gave back None", help="Use return to send the greeting back, not print.")
    if not isinstance(value, str) or "Zuri" not in value:
        raise Failure(f"greet('Zuri') returned {value!r}, which doesn't include the name Zuri",
                      help='Put the name into the greeting, e.g. return f"Hello {name}, welcome to SPARK!"')


@check(runs_without_errors)
def double_works():
    """double(n) returns the number times 2"""
    _needs("double", "double(n)")
    for n, want in [(7, 14), (0, 0), (-3, -6), (2.5, 5.0)]:
        value = _call("double", n)
        if value is None:
            raise Failure(f"double({n}) gave back None", help="Use return n * 2, not print.")
        try:
            right = float(value) == want
        except (TypeError, ValueError):
            right = False
        if not right:
            raise Failure(f"double({n}) returned {value!r}, expected {want}",
                          help="Return the number multiplied by 2: return n * 2")


@check(compiles)
def has_own_function():
    """has a third function of your own with a parameter and return"""
    others = [f for f in _functions() if f.name not in ("greet", "double")]
    if not others:
        raise Failure("only found greet and double", help="Write a third function of your own, with any name you like.")
    good = [f for f in others if f.args.args and _returns_value(f)]
    if not good:
        raise Failure(f"your own function ({others[0].name}) needs a parameter and a return",
                      help=f"For example: def {others[0].name}(something): ... return answer")


@check(compiles)
def all_functions_return():
    """every function uses return"""
    missing = [f.name for f in _functions() if not _returns_value(f)]
    if missing:
        raise Failure(f"these functions don't return anything: {', '.join(missing)}",
                      help="Each function should return its answer, and you print it outside the function.")


@check(compiles)
def calls_and_prints_each():
    """calls each function outside the function and prints the result"""
    t = tree()
    functions = [n for n in t.body if isinstance(n, ast.FunctionDef)]  # from this same tree, so the ids match
    inside = set()
    for f in functions:
        inside |= {id(n) for n in ast.walk(f)}
    called = {n.func.id for n in ast.walk(t)
              if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and id(n) not in inside}
    missing = [f.name for f in functions if f.name not in called]
    if missing:
        raise Failure(f"never called: {', '.join(missing)}",
                      help=f"Call it and print the answer outside the function, e.g. print({missing[0]}(...))")
    printed = [n for n in ast.walk(t) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
               and n.func.id == "print" and id(n) not in inside]
    if len(printed) < 3:
        raise Failure(f"found {len(printed)} print() outside your functions, expected at least 3",
                      help="Print each function's result outside the function.")


@check(compiles)
def comment_above_each_function():
    """has a comment above each function explaining it"""
    lines = source().splitlines()
    missing = []
    for f in _functions():
        first = min([f.lineno] + [d.lineno for d in f.decorator_list]) - 2
        while first >= 0 and not lines[first].strip():
            first -= 1
        above = lines[first].strip() if first >= 0 else ""
        if not (above.startswith("#") and len(re.findall(r"[A-Za-z]+", above)) >= 3):
            missing.append(f.name)
    if missing:
        raise Failure(f"no helpful comment above: {', '.join(missing)}",
                      help="Right above each def, add a comment like # this function doubles a number")
