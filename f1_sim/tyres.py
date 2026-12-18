from abc import ABC, abstractmethod


# Base class shares the lap time calculation through inheritance.
class Tyre(ABC):
    def lap_delta(self, age):
        cliff_loss = 2.0 if age >= self.cliff else 0.0
        return self.base_delta + self.degradation * age + cliff_loss

    @abstractmethod
    def weather_penalty(self, is_wet):
        return 0.0


# Soft shows inheritance and method overriding for dry tyres.
class Soft(Tyre):
    name = "Soft"
    cliff = 8
    base_delta = -0.8
    degradation = 0.15

    def weather_penalty(self, is_wet):
        return 8.0 if is_wet else 0.0


# Medium overrides the weather method and sets its own wear rate.
class Medium(Tyre):
    name = "Medium"
    cliff = 12
    base_delta = 0.0
    degradation = 0.08

    def weather_penalty(self, is_wet):
        return 8.0 if is_wet else 0.0


# Hard inherits the calculation with the lowest degradation.
class Hard(Tyre):
    name = "Hard"
    cliff = 16
    base_delta = 0.6
    degradation = 0.04

    def weather_penalty(self, is_wet):
        return 8.0 if is_wet else 0.0


# Wet demonstrates polymorphism by reversing the weather penalty.
class Wet(Tyre):
    name = "Wet"
    cliff = 12
    base_delta = 0.5
    degradation = 0.12

    def weather_penalty(self, is_wet):
        return 0.0 if is_wet else 5.0
