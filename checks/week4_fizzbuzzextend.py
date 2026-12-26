"""Week 4 Extension: FizzBuzz with your own numbers and words"""
import ast
import re

from spark_grader import Failure, check, comments, crash_message, run, tree

TITLE = "Week 4 Extension: FizzBuzz Extend"
FILE = "week4_fizzbuzzextend.py"
FILLER_COMMENT = re.compile(r"^#\s*(line\s*\d*|code|comment|todo|\d+|stuff|here)?\s*$", re.I)
# The order the program must ask its questions in (this must match the assignment)
QUESTIONS = "the number to count to, the first divisor, the second divisor, the word for the first divisor, the word for the second divisor"


def expected(n, d1, w1, d2, w2):
    out = []
    for i in range(1, n + 1):
        if i % d1 == 0 and i % d2 == 0:
            out.append(w1 + w2)
        elif i % d1 == 0:
            out.append(w1)
        elif i % d2 == 0:
            out.append(w2)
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


def _run(case):
    n, d1, w1, d2, w2 = case
    result = run([n, d1, d2, w1, w2])  # typed in the order the assignment asks for
    if result.error and "invalid literal for int()" in result.error:
        # a word was typed where the program wanted a number: the questions are in a different order
        raise Failure("your program asked its questions in a different order than the assignment",
                      help=f"Ask exactly 5 questions, in this order: {QUESTIONS}.")
    if result.error and "more input" in result.error:
        raise Failure("your program asked more questions than expected",
                      help=f"Ask exactly 5 questions, in this order: {QUESTIONS}.")
    if result.crashed:
        raise crash_message(result, FILE)
    return result


def _check_case(case):
    n, d1, w1, d2, w2 = case
    want = expected(*case)
    label = f"counting to {n} with {d1} = {w1} and {d2} = {w2}"
    result = _run(case)
    try:
        got = _answers(result, want, w1 + w2)
    except Failure as f:
        raise Failure(f"{label}, {f.rationale}", help=f.help)
    for i, (g, w) in enumerate(zip(got, want)):
        if g.lower() != w.lower():
            hint = "Check the rule for this number."
            if w == w1 + w2 and g.lower() in (w1.lower(), w2.lower()):
                hint = "Check for divisible by both numbers first, before checking each one on its own."
            elif g.lower() in ("fizz", "buzz", "fizzbuzz"):
                hint = "Use the words and numbers the user typed in, not Fizz and Buzz."
            elif w.isdigit():
                hint = "This number isn't divisible by either number, so print the number itself."
            raise Failure(f"{label}, line {i + 1} should be {w} but your program printed {g}", help=hint)


@check()
def exists():
    """week4_fizzbuzzextend.py exists"""


@check(exists)
def compiles():
    """week4_fizzbuzzextend.py has no syntax errors"""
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
    _run((24, 4, "Bang", 6, "Pop"))


@check(runs_without_errors)
def correct_for_bang_pop():
    """counting to 24 with 4 = Bang and 6 = Pop prints the right words"""
    _check_case((24, 4, "Bang", 6, "Pop"))


@check(runs_without_errors)
def correct_for_other_choices():
    """works with other numbers and words too"""
    for case in [(15, 3, "Fizz", 5, "Buzz"), (21, 2, "Tick", 7, "Tock"), (1, 4, "Bang", 6, "Pop")]:
        _check_case(case)


@check(compiles)
def has_comments():
    """has at least 2 meaningful comments"""
    meaningful = [c for c in comments()
                  if not FILLER_COMMENT.match(c) and len(re.findall(r"[A-Za-z]+", c)) >= 3]
    if len(meaningful) < 2:
        raise Failure(f"found {len(meaningful)} meaningful comment(s), expected at least 2",
                      help="Explain what your code does, e.g. # check if the number is divisible by both divisors")
