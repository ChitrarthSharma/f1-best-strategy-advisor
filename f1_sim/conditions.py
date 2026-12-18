# Encapsulation keeps event schedules and lap queries together.
class RaceConditions:
    def __init__(self, rain_laps=(), safety_car_laps=()):
        self.rain_laps = set(rain_laps)
        self.safety_car_laps = set(safety_car_laps)

    def is_wet(self, lap):
        return lap in self.rain_laps

    def is_safety_car(self, lap):
        return lap in self.safety_car_laps

    def add_rain(self, lap):
        self.rain_laps.add(lap)

    def add_safety_car(self, lap):
        self.safety_car_laps.add(lap)
