import random


DOWN_NAMES = ("1st", "2nd", "3rd", "4th")
STARTING_DISTANCE = 10


def yardage(yards):
    unit = "yard" if yards == 1 else "yards"
    return f"{yards} {unit}"


def read_choice(prompt, choices, error):
    while True:
        choice = input(prompt).strip().upper()
        if choice in choices:
            return choice
        print(error)


def resolve_play(choice, rng):
    if choice == "R":
        gained = rng.randint(1, 4)
        return gained, f"Run gains {yardage(gained)}"

    if rng.random() < 0.5:
        return 0, "Incomplete pass. No yards gained"

    gained = rng.randint(3, 8)
    return gained, f"Complete! Pass gains {yardage(gained)}"


def play_drive(rng):
    yards_to_goal = STARTING_DISTANCE

    for down in DOWN_NAMES:
        print(f"\n{down} down, {yardage(yards_to_goal)} to goal.")
        choice = read_choice(
            "Choose R for Run or P for Pass: ",
            ("R", "P"),
            "Please enter R for Run or P for Pass",
        )
        gained, outcome = resolve_play(choice, rng)
        yards_to_goal -= gained

        if yards_to_goal <= 0:
            action = "reach" if yards_to_goal == 0 else "cross"
            print(f"{outcome}. You {action} the goal line. Touchdown!")
            return

        print(f"{outcome}. {yardage(yards_to_goal)} to goal.")

    print("The drive is over. You lose after four downs without a touchdown.")


def main():
    print("Fourth & Goal")
    rng = random.Random()

    while True:
        try:
            play_drive(rng)
        except EOFError:
            print("\nInput ended. Drive cancelled.")
            break

        try:
            replay = read_choice(
                "\nPlay again? (Y/N) ",
                ("Y", "N"),
                "Please enter Y for Yes or N for No.",
            )
        except EOFError:
            print("\nInput ended. Exiting the game.")
            break

        if replay == "N":
            break

    print("Thanks for playing!")


if __name__ == "__main__":
    main()
