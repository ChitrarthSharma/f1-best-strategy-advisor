from strategy import Strategy
from tyres import Wet


# Encapsulation protects car state. Composition gives each car a Strategy.
class Car:
    def __init__(self, driver, team, pace_offset, strategy, grid=1):
        self.grid = grid
        self.cliff_laps = 0
        self.__driver = driver
        self.__team = team
        self.__pace_offset = pace_offset
        self.__strategy = strategy
        self.__current_tyre = strategy.start
        self.__tyre_age = 0
        self.__total_time = 0.0

    @property
    def driver(self):
        return self.__driver

    @property
    def team(self):
        return self.__team

    @property
    def pace_offset(self):
        return self.__pace_offset

    @property
    def strategy(self):
        return self.__strategy

    @property
    def current_tyre(self):
        return self.__current_tyre

    @property
    def tyre_age(self):
        return self.__tyre_age

    @property
    def total_time(self):
        return self.__total_time

    def set_plan(self, strategy):
        self.__strategy = strategy
        self.__current_tyre = strategy.start

    def resume(self, tyre, age):
        self.set_plan(Strategy(tyre, []))
        self.__tyre_age = age
        self.cliff_laps = 0

    def finish_lap(self, seconds, safety, wet, new_tyre):
        self.__total_time += seconds
        if new_tyre:
            self.__current_tyre = new_tyre
            self.__tyre_age = 0
        elif not safety:
            self.__tyre_age += 1
            if isinstance(self.current_tyre, Wet) and not wet:
                self.__tyre_age += 1  # Double wear on dry asphalt.

    def regroup(self, leader_time, index):
        self.__total_time = leader_time + 0.5 * index

    # Dunder methods support sorting and readable printing.
    def __lt__(self, other):
        return self.total_time < other.total_time

    def __str__(self):
        return f"{self.driver} ({self.team}) {self.current_tyre.name} {self.total_time:.3f}s"
