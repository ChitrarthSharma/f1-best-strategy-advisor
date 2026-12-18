from conditions import RaceConditions
from advisor import StrategyAdvisor
from track import TRACKS
from tyres import Soft, Medium, Hard, Wet


def number(prompt, low, high, default=None):
    while True:
        try:
            answer = input(prompt).strip()
            if not answer and default is not None:
                return default
            value = int(answer)
            if low <= value <= high:
                return value
        except ValueError:
            pass
        print(f"Enter a whole number from {low} to {high}.")


def conditions(laps):
    while True:
        weather = input("Weather (dry or rain start-end, e.g. 5-10): ").strip().lower()
        if weather == "dry":
            rain = []
            break
        try:
            start, end = map(int, weather.removeprefix("rain ").split("-"))
            if 1 <= start <= end <= laps:
                rain = range(start, end + 1)
                break
        except ValueError:
            pass
        print(f"Enter dry or an ordered lap range within 1-{laps}.")
    safety = number("Safety car lap (blank or 0 for none): ", 0, laps, 0)
    return RaceConditions(rain, [safety] if safety else [])


def display(advisor):
    print("Top strategies for", advisor.track)
    results = advisor.best()
    if not results:
        print("No legal remaining plan on the even-lap grid.")
        print("Check prior compound use or pit outside the search grid.")
        return
    for rank, (position, seconds, plan, gap, reason) in enumerate(results, 1):
        print(f"{rank}. {plan}")
        print(f"   P{position} | {seconds:.3f}s | {gap}")
        print("  ", reason)
    print("RECOMMENDED:", results[0][2])


def main():
    print("F1 Best Strategy Advisor")
    for index, track in enumerate(TRACKS, 1):
        print(index, track)
    track = TRACKS[number("Track: ", 1, len(TRACKS)) - 1]
    mode = number("1 Start / 2 Mid-race: ", 1, 2)
    if mode == 1:
        position = number("Grid position (1-10): ", 1, 10)
    else:
        position = number("Current position (1-10): ", 1, 10)
    rating = number("Pace (1 slowest to 5 fastest): ", 1, 5)
    events = conditions(track.laps)
    advisor = StrategyAdvisor(track, position, rating, events)
    if mode == 2:
        completed = number("Last completed lap: ", 1, track.laps - 1)
        choices = [Soft, Medium, Hard, Wet]
        tyre = choices[number("1 Soft / 2 Medium / 3 Hard / 4 Wet: ", 1, 4) - 1]()
        wear = 0
        possible = {0}
        for lap in range(completed, 0, -1):
            if not events.is_safety_car(lap):
                wear += 1
                if isinstance(tyre, Wet) and not events.is_wet(lap):
                    wear += 1
                possible.add(wear)
        while True:
            age = number(f"Tyre age in wear units (0-{wear}): ", 0, wear)
            if age in possible:
                break
            print("That wear is impossible for this tyre and weather.")
        advisor.resume(completed, tyre, age, position)
        print("Estimated totals use simulated rival times and 0.5s gaps.")
        if not events.rain_laps:
            if advisor.rule_met:
                print("Assuming a different dry compound was used earlier.")
            else:
                print("Only the current compound is known for the dry rule.")
    display(advisor)


if __name__ == "__main__":
    main()
