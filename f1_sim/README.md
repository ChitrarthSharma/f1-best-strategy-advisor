# F1 Best Strategy Advisor

Run these commands from the project root with Python 3.9 or later. The
program uses only the standard library.

```sh
python3 f1_sim/main.py
python3 f1_sim/tests.py
```

Enter one car. The advisor creates nine rivals with fixed Medium/Hard or
Hard/Medium plans. Their pace offsets range from −0.20 to +0.20 seconds.
Rivals retain their dry plans in rain, so wet-weather advantages can be large.

## Try the three stages

Choose track 1 for Monza (20 laps, 82 s), 2 for Silverstone (24 laps,
90 s) or 3 for Spa (28 laps, 105 s). Distances and times are teaching
presets. Enter one answer per prompt.

| Run | Answers in order | Expected recommendation |
|---|---|---|
| Start, dry | 1, 1, 4, 3, dry, 0 | Soft → L8 Medium |
| Rain and safety car | 1, 1, 4, 3, 1-8, 8 | Wet → L8 Medium |
| Mid-race | 1, 2, 4, 3, dry, 0, 10, 2, 10 | Medium → L12 Soft |

Rain includes both endpoints. A blank safety-car answer or 0 means none.
L8 means pit **after** lap 8. Plans are ranked by finish position, then
elapsed time, then text for ties. The gap is to the car ahead, or to P2 for
a winner. The reason shows remaining stint lengths and actual cliff loss.

## Model in seconds

```text
pace offset = (3 − rating) × 0.10
green lap = track base + pace offset + tyre delta + degradation × age
          + cliff + weather + start + dirty air − 0.03 × lap + pit loss
safety car lap = 1.4 × track base − 0.03 × lap + reduced pit loss
```

| Tyre | Delta | Degradation | Cliff age |
|---|---:|---:|---:|
| Soft | −0.8 | 0.15 | 8 |
| Medium | 0 | 0.08 | 12 |
| Hard | +0.6 | 0.04 | 16 |
| Wet | +0.5 | 0.12 | 12 |

- On green lap 1, add 0.25 s per slot behind P1. From lap 2, add 0.3 s
  when the preceding car is at most 1.0 s ahead at lap start.
- Age starts at zero. Add 2 s on every green lap starting at or beyond
  the cliff. Dry tyres lose 8 s in rain. Wet tyres lose 5 s in the dry
  and age by two units on dry green laps. Otherwise wear is one unit.
- A stop costs 20 s and resets age for the next lap. Under the safety car,
  every driver gets the same base time, wear freezes and a stop costs 10 s.
  Sort after pit charges and set consecutive gaps to 0.5 s. The safety car
  overrides the usual start, traffic, weather and tyre terms.

## Search and mid-race assumptions

Pre-race plans have one or two stops on distinct even laps before the finish.
Try all dry compounds, adding Wet when rain is scheduled. Dry races require
two distinct dry compounds. Any rain waives that rule. Each legal candidate
runs on a deep copy of the ten-car race. The advisor searches the supplied
conditions directly so rain can bring a previously unranked plan into the top three.

In mid-race mode enter current position instead of grid, the last completed
lap, fitted tyre and age in wear units. The advisor replays the rivals with
a provisional Medium starter in your slot, then places you at the supplied
position. The fastest rival's time anchors the field with estimated 0.5 s
gaps. Total times are estimates. A dry tyre younger than the number of
completed green laps is assumed to follow a different dry compound.
Otherwise only the current tyre is known. Search zero to two future stops,
keeping the current tyre until the first stop. Fewer than three plans may
remain. An unmet dry rule with no even lap left produces a warning.

## Class diagram

```text
StrategyAdvisor
  |-- Track
  |-- Car (user)
  +-- Race
       |-- Track and RaceConditions
       +-- Car × 10 (includes user)
            |-- Tyre (fitted)
            +-- Strategy
                 |-- Tyre (starting)
                 +-- PitStop × 0..2 --> Tyre

Tyre (abstract) <|-- Soft, Medium, Hard, Wet
Exception <|-- InvalidStrategyError (raised by Strategy.validate)
```

## Five viva questions

1. **Why use an abstract Tyre?** All compounds share lap_delta but must
   provide their own weather_penalty implementation.
2. **Where is polymorphism used?** Race calls weather_penalty on the fitted
   tyre. Python selects the subclass method.
3. **What does encapsulation protect?** Car exposes age and elapsed time
   through read-only properties and changes them through methods.
4. **Why deepcopy?** Each trial mutates cars and times. Independent copies
   preserve the same starting state for every plan.
5. **How does sorting work?** Car.__lt__ compares elapsed times. The advisor
   sorts result tuples with position first and elapsed time second.
