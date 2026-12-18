from exceptions import InvalidStrategyError
from tyres import Wet


# Composition pairs a pit lap with the tyre fitted at the end of it.
class PitStop:
    def __init__(self, lap, tyre):
        self.lap = lap
        self.tyre = tyre


# Composition combines a starting tyre and pit stops into a plan.
class Strategy:
    def __init__(self, start, stops):
        self.start = start
        self.stops = stops

    def validate(self, total_laps, rain_laps, completed=0, rule_met=False):
        if len(self.stops) > 2 or (not completed and not self.stops):
            raise InvalidStrategyError("Plan one or two stops before the race.")
        previous = 0
        dry = set()
        if not isinstance(self.start, Wet):
            dry.add(self.start.name)
        for stop in self.stops:
            if not isinstance(stop.lap, int) or not completed < stop.lap < total_laps:
                raise InvalidStrategyError("Choose a future lap before the finish.")
            if stop.lap % 2 or stop.lap - previous < 2:
                raise InvalidStrategyError("Use increasing even laps at least two laps apart.")
            previous = stop.lap
            if not isinstance(stop.tyre, Wet):
                dry.add(stop.tyre.name)
        if not rain_laps and not rule_met and len(dry) < 2:
            raise InvalidStrategyError("Use two different dry compounds in a dry race.")

    def __str__(self):
        parts = [self.start.name]
        for stop in self.stops:
            parts.append(f"L{stop.lap} {stop.tyre.name}")
        if not self.stops:
            parts.append("stay out")
        return " -> ".join(parts)
