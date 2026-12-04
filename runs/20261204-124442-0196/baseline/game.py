"""Fourth & Goal, a single-player terminal football game."""

import random


def ask(prompt, choices, error):
    while True:
        answer = input(prompt).strip().lower()
        if answer in choices:
            return choices[answer]
        print(error)


def play_drive():
    yards_to_goal = 10

    for down in range(1, 5):
        unit = "yard" if yards_to_goal == 1 else "yards"
        print(f"\nDown {down} of 4 | {yards_to_goal} {unit} to goal")
        play = ask(
            "Call a play: [R]un or [P]ass? ",
            {"r": "run", "run": "run", "p": "pass", "pass": "pass"},
            "Invalid play. Enter Run or Pass.",
        )

        if play == "run":
            gain = random.randint(1, 4)
            unit = "yard" if gain == 1 else "yards"
            print(f"You run for {gain} {unit}.")
        elif random.randrange(2) == 0:
            gain = 0
            print("Incomplete pass. No gain.")
        else:
            gain = random.randint(3, 8)
            print(f"Pass complete for {gain} yards.")

        yards_to_goal -= gain
        if yards_to_goal <= 0:
            print("Touchdown! You win!")
            return

    unit = "yard" if yards_to_goal == 1 else "yards"
    print(f"Turnover on downs. You came up {yards_to_goal} {unit} short.")


def main():
    print("Fourth & Goal")
    print("Score from 10 yards out in four downs.")
    print("Run for 1–4 yards, or pass for 3–8 yards with a 50% chance of no gain.")

    while True:
        play_drive()
        if not ask(
            "\nStart a fresh drive? [Y/N] ",
            {"y": True, "yes": True, "n": False, "no": False},
            "Enter Yes or No.",
        ):
            return


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nGame ended.")
