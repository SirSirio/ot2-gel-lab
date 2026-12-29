"""What the check of a way says: a finding, the two boxes to show for it, and the contacts that are meant. The check itself: src/ot2/clearance.py."""

from __future__ import annotations

from dataclasses import dataclass
from typing import AbstractSet, Literal, Optional, Tuple, Union

import numpy as np
from pylabrobot.resources import Resource

Kind = Literal["collision", "stands in", "touches", "very close"]


@dataclass(frozen=True)
class Box:
    """`x`, `y`, `z` is the middle, `size` along its own sides, in mm. `turn` is in degrees, seen from above."""
    name: str
    x: float
    y: float
    z: float
    size: Tuple[float, float, float]
    turn: float = 0.0
    whole: Optional[Box] = None         # if this is only a slice of a thing: the whole thing, for a picture

    @property
    def bottom(self) -> float:
        return self.z - self.size[2] / 2

    @property
    def top(self) -> float:
        return self.z + self.size[2] / 2

    @property
    def radius(self) -> float:
        """Seen from above, from the middle to a corner."""
        return float(np.hypot(self.size[0], self.size[1])) / 2


@dataclass(frozen=True)
class Allowed:
    """A contact that is meant. `why` is for people: every exception must be explained.

    `thing`: the resource, or its name. `parts`: names; only these parts of what moves, None means all. `nearest`: so many mm it may come
    near without a word. 0 means that it may touch. Nearer than that is reported as always. `enter`: it may also go into the thing, for a
    machine with an opening that PyLabRobot does not know.
    """
    thing: Union[str, Resource]
    parts: Optional[AbstractSet[str]] = None
    nearest: float = 0.0
    enter: bool = False
    why: str = ""

    @property
    def name(self) -> str:
        return self.thing.name if isinstance(self.thing, Resource) else self.thing

    def fits(self, part: str, thing: str) -> bool:
        return thing == self.name and (self.parts is None or part in self.parts)


@dataclass(frozen=True)
class Finding:
    """What the kinds mean:

        collision       the part would go into the thing; `stop` says how far the movement can go
        stands in       the part is in the thing already, and this movement does not bring it deeper: it may get out
        touches         less than 0.05 mm of air, and not more than 0.5 mm deep
        very close      nearer than the margin
    """
    kind: Kind
    part: str                               # what moves
    thing: str                              # what is in its way; it may move, too
    at: Tuple[float, float, float]          # about where they meet, or are nearest: mm in the tree
    depth: float                            # mm: the deepest in this one movement. The next movements may go deeper, so it does not say
                                            # how far away the thing must be
    gap: float                              # mm: how near it comes; 0 if they meet
    when: float                             # 0 to 1: at which part of the movement they meet, or are nearest
    stop: float                             # 0 to 1: so far it can go and still keep the margin
    boxes: Tuple[Box, Box]                  # the part and the thing at that moment, for a picture
    already: bool = False                   # it was in there before the movement began

    def __str__(self) -> str:
        where = "at x {:.0f}, y {:.0f}, height {:.0f} mm".format(*self.at)
        if self.kind == "collision":
            return f"{self.part} would {'go deeper into' if self.already else 'hit'} {self.thing} {where}"
        if self.kind == "stands in":
            return f"{self.part} stands in {self.thing} already, {where}"
        if self.kind == "touches":
            return f"{self.part} would touch {self.thing} {where}"
        return f"{self.part} comes very close to {self.thing}: {round(self.gap, 1):g} mm, {where}"
