from datetime import datetime
from dataclasses import dataclass
from enums import BeliefValue

@dataclass
class Belief:
    value: BeliefValue
    time: datetime
    room_name: str
    source: str