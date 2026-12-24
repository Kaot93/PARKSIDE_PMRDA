"""Offline-only abstract collision recovery policy; no hardware interface.

Clearance and turn are dimensionless model units, not mower settings.
This is a proposal for simulation, not production firmware or safety validation.
"""
from dataclasses import dataclass
from enum import Enum

class Side(Enum):
    LEFT = "left"
    RIGHT = "right"
    BOTH = "both"

@dataclass(frozen=True)
class Proposal:
    clearance: int
    direction: int
    turn: int
    stop: bool = False

def propose(side: Side, repeated: int, safety_permitted: bool) -> Proposal:
    """Return a hypothetical recovery suggestion for an offline simulator."""
    if repeated < 0:
        raise ValueError("collision count must be nonnegative")
    if not safety_permitted or repeated >= 3:
        return Proposal(0, 0, 0, True)
    direction = -1 if side is Side.RIGHT else 1
    if repeated % 2:
        direction = -direction
    return Proposal(1 + repeated, direction, 1 + repeated)
