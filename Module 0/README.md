# Classic AI & ML

## Module 0 - Expert System
A simulated outdoor environment and a rule-based air conditioning system.

## Usage
~~~bash
python ex00/environment.py spring | python ex01/expert_system.py 20 22
cat tests/chaos.txt | python ex01/expert_system.py
~~~

## How it works
- Environment: daily sine wave per season, plus small random noise.
- Expert system: 3 states (heating, cooling, nothing) with hysteresis.
