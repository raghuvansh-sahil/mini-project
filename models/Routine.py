from dataclasses import dataclass
from enums import BeliefValue

@dataclass
class Routine:
    day: int
    seconds: float
    trigger: BeliefValue
    do: BeliefValue
    confidence: float = 1.0