import copy
from itertools import combinations, product

from car import Car
from exceptions import InvalidStrategyError
from race import Race
from strategy import PitStop, Strategy
from tyres import Soft, Medium, Hard, Wet

# Driver, pace offset, starting tyre, replacement tyre, approximate pit window.
RIVALS = [
    ("VER", -0.20, Medium, Hard, 0.4),
    ("NOR", -0.15, Hard, Medium, 0.6),
    ("LEC", -0.10, Medium, Hard, 0.5),
    ("HAM", -0.05, Hard, Medium, 0.5),
    ("PIA", 0.00, Medium, Hard, 0.4),
    ("RUS", 0.05, Hard, Medium, 0.6),
    ("ALO", 0.10, Medium, Hard, 0.5),
    ("SAI", 0.15, Hard, Medium, 0.5),
    ("GAS", 0.20, Medium, Hard, 0.4),
]


# Composition: the advisor builds a Race from a Track and ten Car objects.
class StrategyAdvisor:
    def __init__(self, track, grid, rating, conditions=None):
        self.track = track
        self.rule_met = False
        self.user = Car("YOU", "Player", (3 - rating) * 0.1, Strategy(Medium(), []), grid)
        cars = []
        for code, pace, first, last, fraction in RIVALS:
            lap = 2 * round(track.laps * fraction / 2)
            plan = Strategy(first(), [PitStop(lap, last())])
            cars.append(Car(code, "Rival", pace, plan))
        cars.insert(grid - 1, self.user)
        for slot, car in enumerate(cars, 1):
            car.grid = slot
        self.race = Race(track, cars, conditions)

    def resume(self, completed, tyre, age, position):
        # Estimate rival wear from their fixed plans, then impose the given order.
        while self.race.current_lap < completed:
            self.race.step()
        order = self.race.classification()
        order.remove(self.user)
        reference = order[0].total_time
        order.insert(position - 1, self.user)
        for index, car in enumerate(order):
            car.regroup(reference, index)
        self.user.resume(tyre, age)
        green = completed
        for lap in self.race.conditions.safety_car_laps:
            if lap <= completed:
                green -= 1
        # A younger dry tyre implies an earlier stop. Assume a different dry start.
        self.rule_met = age < green and not isinstance(tyre, Wet)

    def candidates(self):
        compounds = [Soft, Medium, Hard]
        if self.race.conditions.rain_laps:
            compounds.append(Wet)
        completed = self.race.current_lap
        laps = [lap for lap in range(2, self.track.laps, 2) if lap > completed]
        starts = [tyre() for tyre in compounds]
        counts = [1, 2]
        if completed:
            starts = [self.user.current_tyre]
            counts = [0, 1, 2]
        for count in counts:
            for dates in combinations(laps, count):
                for tyres in product(compounds, repeat=count):
                    stops = [PitStop(lap, tyre()) for lap, tyre in zip(dates, tyres)]
                    for start in starts:
                        plan = Strategy(start, stops)
                        try:
                            plan.validate(self.track.laps, self.race.conditions.rain_laps,
                                          completed, self.rule_met)
                        except InvalidStrategyError:
                            continue
                        yield plan

    def evaluate(self, plan):
        trial = copy.deepcopy(self.race)
        car = trial.cars[self.user.grid - 1]
        car.set_plan(plan)
        trial.run()
        order = trial.classification()
        index = order.index(car)
        if index == 0:
            gap = f"{order[1].total_time - car.total_time:.3f}s ahead of {order[1].driver}"
        else:
            ahead = order[index - 1]
            gap = f"{car.total_time - ahead.total_time:.3f}s behind {ahead.driver}"
        reason = self.explain(plan, car)
        return index + 1, round(car.total_time, 6), str(plan), gap, reason

    def explain(self, plan, car):
        ends = [stop.lap for stop in plan.stops] + [self.track.laps]
        start = self.race.current_lap
        lengths = []
        for end in ends:
            lengths.append(str(end - start))
            start = end
        reason = "Stints " + "/".join(lengths) + f" laps, cliff cost {2 * car.cliff_laps}s."
        for stop in plan.stops:
            if self.race.conditions.is_safety_car(stop.lap):
                reason += " Safety-car stop saves 10s."

        return reason

    def best(self):
        return sorted(self.evaluate(plan) for plan in self.candidates())[:3]
