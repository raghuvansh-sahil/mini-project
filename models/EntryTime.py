from dataclasses import dataclass

@dataclass
class EntryTime:
    day: int
    seconds: float
    confidence: float = 1.0