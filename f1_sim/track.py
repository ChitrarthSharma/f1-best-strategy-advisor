# Composition: a Race uses a Track for distance and timing.
class Track:
    def __init__(self, name, laps, base_lap_time):
        self.name = name
        self.laps = laps
        self.base_lap_time = base_lap_time

    def __str__(self):
        return f"{self.name} ({self.laps} laps)"


TRACKS = [Track("Monza", 20, 82), Track("Silverstone", 24, 90),
          Track("Spa", 28, 105)]
