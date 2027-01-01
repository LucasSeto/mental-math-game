#!/usr/bin/env python3
"""A small, dependency-free mental math game for the terminal."""

from fractions import Fraction
import random

# On Unix, importing readline enables cursor movement and in-line editing for
# input(). Windows' console input provides the same editing keys natively.
try:
    import readline  # noqa: F401
except ImportError:
    pass


QUIT_WORDS = {"quit", "exit"}


def banner():
    print(r"""
 __  __              _        _   __  __       _   _
|  \/  | ___ _ __ | |_ __ _| | |  \/  | __ _| |_| |__
| |\/| |/ _ \ '_ \| __/ _` | | | |\/| |/ _` | __| '_ \
| |  | |  __/ | | | || (_| | | | |  | | (_| | |_| | | |
|_|  |_|\___|_| |_|\__\__,_|_| |_|  |_|\__,_|\__|_| |_|
                  M E N T A L   M A T H
""")


def ask(prompt):
    """Read a line, treating quit/exit as a graceful shutdown everywhere."""
    try:
        answer = input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print("\nThanks for playing!")
        raise SystemExit(0)
    if answer.lower() in QUIT_WORDS:
        print("Thanks for playing!")
        raise SystemExit(0)
    return answer


def choose(prompt, choices):
    while True:
        answer = ask(prompt).lower()
        if answer in choices:
            return answer
        print("Please choose " + ", ".join(choices) + ".")


def operands(kind, difficulty, operation):
    if operation == "mix":
        operation = random.choice(["+", "*"])
    if kind == "integer":
        limit = (10, 50, 200)[difficulty - 1]
        a, b = random.randint(-limit, limit), random.randint(-limit, limit)
        answer = a + b if operation == "+" else a * b
        if operation == "+" and b < 0:
            return f"{a} - {abs(b)} = ?", answer
        if operation == "+" and a < 0 < b:
            return f"{b} - {abs(a)} = ?", answer
        return f"{a} {operation} {b} = ?", answer

    if kind == "fraction":
        max_denominator = (5, 10, 16)[difficulty - 1]
        d1 = random.randint(2, max_denominator)
        d2 = random.randint(2, max_denominator)
        n1 = random.randint(-d1 * (1 if difficulty == 1 else 2), d1 * (1 if difficulty == 1 else 2))
        n2 = random.randint(-d2 * (1 if difficulty == 1 else 2), d2 * (1 if difficulty == 1 else 2))
        first, second = Fraction(n1, d1), Fraction(n2, d2)
        result = first + second if operation == "+" else first * second
        if operation == "+" and second < 0:
            return f"{first} - {abs(second)} = ?", result
        if operation == "+" and first < 0 < second:
            return f"{second} - {abs(first)} = ?", result
        return f"{first} {operation} {second} = ?", result

    places = (1, 2, 2)[difficulty - 1]
    scale = 10 ** places
    max_whole = (10, 50, 100)[difficulty - 1]
    a = random.randint(-max_whole * scale, max_whole * scale)
    b = random.randint(-max_whole * scale, max_whole * scale)
    first, second = a / scale, b / scale
    answer = round(first + second if operation == "+" else first * second, places)
    if operation == "+" and second < 0:
        return f"{first:.{places}f} - {abs(second):.{places}f} = ? (round to {places} decimal place{'s' if places != 1 else ''})", answer
    if operation == "+" and first < 0 < second:
        return f"{second:.{places}f} - {abs(first):.{places}f} = ? (round to {places} decimal place{'s' if places != 1 else ''})", answer
    return f"{first:.{places}f} {operation} {second:.{places}f} = ? (round to {places} decimal place{'s' if places != 1 else ''})", answer


def parse_fraction(text):
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        return None


def play_round(kind, difficulty, operation, score):
    question, correct = operands(kind, difficulty, operation)
    print("\n" + "-" * 52)
    print(f"  SCORE  Right: {score['right']}   Wrong: {score['wrong']}")
    print("  YOUR NEXT CHALLENGE")
    print("  " + question)
    print("-" * 52)
    while True:
        entry = ask("Your answer (or quit): ")
        if kind == "fraction":
            guess = parse_fraction(entry)
            if guess is not None:
                break
            print("Enter a number, or a fraction like 3/4.")
        else:
            try:
                guess = float(entry)
                break
            except ValueError:
                print("Enter a number.")
    if kind == "decimal":
        places = (1, 2, 2)[difficulty - 1]
        right = round(guess, places) == correct
    else:
        right = guess == correct
    if right:
        print("Right! Nice work.")
        score["right"] += 1
    else:
        print(f"Not quite. The answer was {correct}.")
        score["wrong"] += 1


def main():
    banner()
    print("Choose a problem type:")
    kind_choice = choose("  1 integer / 2 fraction / 3 decimal: ",
                         {"1", "2", "3", "integer", "int", "fraction", "frac", "decimal", "dec"})
    kind = {"1": "integer", "int": "integer", "2": "fraction", "frac": "fraction",
            "3": "decimal", "dec": "decimal"}.get(kind_choice, kind_choice)
    print("\nChoose your difficulty:")
    difficulty_choice = choose("  1 (easy) / 2 (medium) / 3 (hard): ",
                               {"1", "2", "3", "easy", "medium", "hard"})
    difficulty = {"easy": 1, "medium": 2, "hard": 3}.get(difficulty_choice)
    if difficulty is None:
        difficulty = int(difficulty_choice)
    print("\nChoose an operation:")
    operation_choice = choose("  1 addition / 2 multiplication / 3 mix: ",
                              {"1", "2", "3", "addition", "add", "multiplication", "multiply", "mult", "mix", "mixed"})
    operation = {"1": "+", "addition": "+", "add": "+",
                 "2": "*", "multiplication": "*", "multiply": "*", "mult": "*",
                 "3": "mix", "mix": "mix", "mixed": "mix"}[operation_choice]
    print("\nType quit or exit at any prompt to stop. Ctrl+C works too.")
    score = {"right": 0, "wrong": 0}
    while True:
        play_round(kind, difficulty, operation, score)


if __name__ == "__main__":
    main()
