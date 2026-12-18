from conditions import RaceConditions

FUEL_EFFECT = 0.03
PIT_LOSS = 20.0


# Composition: Race coordinates a track, its conditions and the cars.
class Race:
    def __init__(self, track, cars, conditions=None):
        self.track = track
        self.cars = cars
        self.conditions = conditions or RaceConditions()
        self.current_lap = 0

    def classification(self):
        return sorted(self.cars)

    def step(self):
        if self.current_lap >= self.track.laps:
            return
        self.current_lap += 1
        lap = self.current_lap
        safety = self.conditions.is_safety_car(lap)
        wet = self.conditions.is_wet(lap)
        ahead_time = None
        for car in self.classification():
            # Compare both cars at the start of the lap.
            dirty = ahead_time is not None and car.total_time - ahead_time <= 1.0
            ahead_time = car.total_time
            if safety:
                seconds = 1.4 * self.track.base_lap_time
            else:
                seconds = self.track.base_lap_time + car.pace_offset
                if car.tyre_age >= car.current_tyre.cliff:
                    car.cliff_laps += 1
                seconds += car.current_tyre.lap_delta(car.tyre_age)
                # Polymorphism: the fitted tyre supplies the weather cost.
                seconds += car.current_tyre.weather_penalty(wet)
                if lap == 1:
                    seconds += 0.25 * (car.grid - 1)
                elif dirty:
                    seconds += 0.3
            seconds -= FUEL_EFFECT * lap
            new_tyre = None
            for stop in car.strategy.stops:
                if stop.lap == lap:
                    seconds += 10 if safety else PIT_LOSS
                    new_tyre = stop.tyre
                    break
            car.finish_lap(seconds, safety, wet, new_tyre)
        if safety:
            order = self.classification()
            for index, car in enumerate(order):
                car.regroup(order[0].total_time, index)

    def run(self):
        while self.current_lap < self.track.laps:
            self.step()
