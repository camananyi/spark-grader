"""Week 3: Temperature Converter"""
import ast
import re

from spark_grader import Failure, check, comments, crash_message, run, tree

TITLE = "Week 3: Temperature Converter"
FILE = "week3_temp.py"
FILLER_COMMENT = re.compile(r"^#\s*(line\s*\d*|code|comment|todo|\d+|stuff|here)?\s*$", re.I)
LABELS = ["very hot", "warm", "mild", "cold", "very cold"]


def _numbers(out):
    return [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", out.replace(",", ""))]


def _go(direction, temp):
    result = run([direction, temp])
    if result.crashed:
        raise crash_message(result, FILE)
    return result.output


def _expect_number(direction, temp, expected, unit):
    out = _go(direction, temp)
    if not any(abs(n - expected) < 0.05 for n in _numbers(out)):
        start = "C" if direction.upper() == "C" else "F"
        raise Failure(f"for {temp}°{start}, expected to see {expected:.1f}°{unit}",
                      help=("Check your formula: F = (C * 9/5) + 32" if unit == "F"
                            else "Check your formula: C = (F - 32) * 5/9"))


def _labels_in(out):
    """Which weather descriptions the output contains ("cold" doesn't count inside "very cold")."""
    text = out.lower()
    found = {lab for lab in ("very hot", "very cold") if lab in text}
    rest = text.replace("very hot", "").replace("very cold", "")
    found |= {lab for lab in ("warm", "mild", "cold") if lab in rest}
    return found


@check()
def exists():
    """week3_temp.py exists"""


@check(exists)
def compiles():
    """week3_temp.py has no syntax errors"""
    try:
        tree()
    except SyntaxError as e:
        raise Failure(f"Python couldn't read your file: line {e.lineno}: {e.msg}",
                      help="Check that line for a missing quote, bracket, or colon.")


@check(compiles)
def uses_sys_exit():
    """imports sys and uses sys.exit()"""
    t = tree()
    imported = any(isinstance(n, ast.Import) and any(a.name == "sys" for a in n.names) for n in ast.walk(t))
    called = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "exit"
                 and isinstance(n.func.value, ast.Name) and n.func.value.id == "sys" for n in ast.walk(t))
    if not imported:
        raise Failure("didn't find import sys", help="Put import sys on the very first line of your file.")
    if not called:
        raise Failure("didn't find sys.exit()", help="Use sys.exit() to stop the program when the user types something other than C or F.")


@check(compiles)
def runs_without_errors():
    """program runs without any errors"""
    _go("C", "20")
    _go("F", "68")


@check(runs_without_errors)
def converts_c_to_f():
    """converts Celsius to Fahrenheit correctly"""
    for c, f in [(20, 68.0), (37, 98.6), (0, 32.0), (-40, -40.0)]:
        _expect_number("C", c, f, "F")


@check(runs_without_errors)
def converts_f_to_c():
    """converts Fahrenheit to Celsius correctly"""
    for f, c in [(98.6, 37.0), (32, 0.0), (212, 100.0)]:
        _expect_number("F", f, c, "C")


@check(converts_c_to_f, converts_f_to_c)
def accepts_lowercase():
    """accepts lowercase c and f too"""
    try:
        _expect_number("c", 20, 68.0, "F")
        _expect_number("f", 212, 100.0, "C")
    except Failure:
        raise Failure("typing a lowercase c or f didn't convert the temperature",
                      help="Turn the answer into one case before comparing, e.g. if conversion.upper() == \"C\":")


@check(converts_c_to_f, converts_f_to_c)
def rounds_to_one_decimal():
    """rounds the result to 1 decimal place"""
    for direction, temp, expected in [("C", 21.3, "70.3"), ("F", 100, "37.8")]:
        out = _go(direction, temp)
        if re.search(r"\d\.\d{2,}", out):
            raise Failure(f"for {temp}°{direction}, your output has more than 1 decimal place (expected {expected})",
                          help="Use round(number, 1) on your answer before printing it.")


@check(converts_c_to_f, converts_f_to_c)
def weather_descriptions():
    """prints the right weather description, whichever way you convert"""
    # Fahrenheit inputs are chosen so the Celsius value comes out exact (no rounding surprises)
    cases = [("C", 40, 40, "very hot"), ("C", 36, 36, "very hot"), ("C", 35, 35, "warm"), ("C", 26, 26, "warm"),
             ("C", 25, 25, "mild"), ("C", 16, 16, "mild"), ("C", 15, 15, "cold"), ("C", 6, 6, "cold"),
             ("C", 5, 5, "very cold"), ("C", -10, -10, "very cold"),
             ("F", 104, 40, "very hot"), ("F", 95, 35, "warm"), ("F", 86, 30, "warm"), ("F", 77, 25, "mild"),
             ("F", 68, 20, "mild"), ("F", 59, 15, "cold"), ("F", 50, 10, "cold"), ("F", 41, 5, "very cold"),
             ("F", 14, -10, "very cold")]
    for direction, temp, celsius, want in cases:
        found = _labels_in(_go(direction, temp))
        where = f"{temp}°C" if direction == "C" else f"{temp}°F ({celsius}°C)"
        if not found:
            raise Failure(f'for {where}, expected "{want.capitalize()}" but no weather description was printed',
                          help="Print the description after either conversion, based on the Celsius temperature.")
        if found != {want}:
            raise Failure(f'for {where}, expected "{want.capitalize()}" but got {", ".join(sorted(found))}',
                          help="Check the numbers in your if/elif/else, especially whether each one uses > or >=.")


@check(runs_without_errors)
def rejects_other_input():
    """says "Input either C or F" and stops if the user types something else"""
    result = run(["x"])
    if result.error and "more input" in result.error:
        raise Failure("after typing x, your program still asked for a temperature",
                      help="Use sys.exit() right after printing the message so the program stops.")
    if result.crashed:
        raise crash_message(result, FILE)
    words = re.sub(r"[^a-z ]", " ", result.output.lower())
    if "input either c or f" not in " ".join(words.split()):
        raise Failure('after typing x, expected to see "Input either C or F"',
                      help='Print exactly: Input either C or F')


@check(compiles)
def has_comments():
    """has at least 3 comments explaining different parts of the code"""
    meaningful = [c for c in comments()
                  if not FILLER_COMMENT.match(c) and len(re.findall(r"[A-Za-z]+", c)) >= 3]
    if len(meaningful) < 3:
        raise Failure(f"found {len(meaningful)} meaningful comment(s), expected at least 3",
                      help="Add a comment above each part, e.g. # convert Celsius to Fahrenheit")
