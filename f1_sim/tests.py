from conditions import RaceConditions
from advisor import StrategyAdvisor
from car import Car
from exceptions import InvalidStrategyError
from race import Race
from strategy import PitStop, Strategy
from track import TRACKS
from tyres import Soft, Medium, Hard, Wet

track = TRACKS[0]
for laps in [[], [1], [3], [20], [4, 4], [8, 6], [2, 4, 6]]:
    try:
        Strategy(Soft(), [PitStop(lap, Hard()) for lap in laps]).validate(20, set())
        assert False
    except InvalidStrategyError:
        pass

advisor = StrategyAdvisor(track, 4, 3)
best = advisor.best()
assert len(best) == 3 and best == advisor.best()
assert advisor.race.current_lap == 0
bad = Strategy(Hard(), [PitStop(2, Soft()), PitStop(4, Soft())])
bad.validate(20, set())
assert best[0][:2] < advisor.evaluate(bad)[:2]
for plan in advisor.candidates():
    front = Car("A", "Team", 0, plan, 1)
    back = Car("B", "Team", 0, plan, 10)
    race = Race(track, [front, back])
    race.step()
    assert abs(back.total_time - front.total_time - 2.25) < 1e-8
    race.run()
    assert front < back


same = Strategy(Soft(), [PitStop(8, Soft())])
try:
    same.validate(20, set())
    assert False
except InvalidStrategyError:
    pass
same.validate(20, {3})
assert Wet().weather_penalty(True) == 0
assert Soft().weather_penalty(True) == 8
sc = RaceConditions([], [2])
car = Car("A", "Team", 0, Strategy(Medium(), [PitStop(2, Soft())]))
race = Race(track, [car], sc)
race.step()
first = car.total_time
race.step()
assert abs(car.total_time - first - (82 * 1.4 - 0.06 + 10)) < 1e-8
assert car.tyre_age == 0
rain = StrategyAdvisor(track, 4, 3, RaceConditions(range(1, 9)))
assert "Wet" in rain.best()[0][2]

mid = StrategyAdvisor(track, 4, 3)
mid.resume(10, Medium(), 10, 4)
assert mid.race.classification()[3] is mid.user
assert all(stop.lap > 10 for plan in mid.candidates() for stop in plan.stops)
assert mid.best() == mid.best()
assert mid.user.tyre_age == 10 and mid.race.current_lap == 10
late = StrategyAdvisor(track, 1, 3)
late.resume(19, Soft(), 2, 1)
assert "stay out" in late.best()[0][2]

assert len(list(advisor.candidates())) == 918
assert len(list(rain.candidates())) == 2448
assert abs(Soft().lap_delta(8) - Soft().lap_delta(7) - 2.15) < 1e-8
for circuit in TRACKS:
    field = StrategyAdvisor(circuit, 1, 3).race.cars
    for car in field:
        car.set_plan(Strategy(Medium(), [PitStop(10, Hard())]))
    # Equalise pace as well as strategy for the whole field.
    identical = [Car(c.driver, "Team", 0, c.strategy, c.grid) for c in field]
    race = Race(circuit, identical)
    race.step()
    race.step()
    assert abs(identical[1].total_time - identical[0].total_time - 0.55) < 1e-8
    race.run()
    assert identical[0] < identical[-1]
print("Tests passed")
