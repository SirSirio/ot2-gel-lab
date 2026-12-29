# Design and decisions

## The idea
Loading a gel by hand is slow and easy to get wrong. The owner had a protocol for an Opentrons OT-2 and printed parts that hold strips and gels. This project makes three things of it, one on top of the other:

1. **The page** (`src/ot2/desk/`): one chooses, sees every sample in its well, ticks off the deck, presses Start.
2. **The protocol** (`src/ot2/gels/`): `plan.py` works out what goes where before anything moves, `load.py` does it.
3. **The 3D lab** (`src/ot2/`, models in `src/plr_models/`): a simulated robot does exactly that, with a check for collisions.

**There is one truth for each thing.** The plan comes from `plan.py`, the used tips from their file. The page only draws, and the lab only does what the protocol sends to the robot. So the page, the run and the picture cannot tell different stories. In the lab
there are two decks: what the program believes, and what is really there. A wrong place in the program therefore goes wrong in the picture, too.

## What the owner has decided

| | |
|---|---|
| Samples | always full strips of 8, 2 to 12 of them. Fewer than 16 samples are loaded by hand |
| Order | by the numbers on the printed racks: odd numbers in one strip, even ones in the other, so that they come out in order in the gel |
| Volumes | the page asks for both: what is in each tube, and what goes into each well. The loading buffer follows from what is in the tube |
| Preview | the page shows the gel, with each sample and each ladder in its well, before anything moves |
| Choices | samples, buffer mixed in or not, ladder. "That's all the program should be able to do" |
| Ladder | chosen for each ladder well by itself, four for each gel: none, ladder 1 or ladder 2. At the left end (wells 1 and 25) it takes the place of the sample |
| Ladder at the left | straight from its tube into the gel, right after its strip, with the one tip that stayed in the column, on the 4th nozzle. The strip is mixed and loaded with 7 tips in one go. No extra tips, and tube 1 is not used |
| Ladders at the right | first, before all strips |
| Rack spacing | the original has 31.35 mm, found by trying on the real robot, and it worked. The drawings say 31.94, and the better protocol uses that |
| Page | three proposals were made; the one with the gel in the middle was built |
| Views | things are shown whole, from where a person could stand. Nothing is cut open |
| The original | stays as it was, mistakes included, beside the better one |
| This repository | of its own, public, with only what the gel lab needs |

## What was decided on the way, and why
- **A copy first, then a better one.** The copy was compared with Opentrons' own simulator, step by step. Only so one knows that a difference in the better protocol is meant.
- **The racks stand where they are drawn, the gels where they were calibrated.** The points of the original for the gel lie inside the wells; its points for the tubes drift, up to 1.7 mm. It worked all the same, because a tip slides down the wall of a tube.
- **Everything is checked before the robot moves:** tips, volumes, places, every pick-up, and the whole run in the simulation. A stop half way would cost samples.
- **A tip counts as used in the moment it is picked up,** and so it does after a stop. The file is `runs/ot2/tips.json`.
- **The air stays in the tip.** The original pushes it into the well; a bubble could lift the sample out. To be judged on a real robot.
- **Contacts by our drawings are told, but are no collision,** where a thin tip slides or gel gives way. The pipette itself must touch nothing.
- **PyLabRobot is not changed.** What its viewer lacks is added while the page is served (`src/base/front.py`).

## What was wrong in the original
The weightiest: from the third strip on the samples do not come out in the order of the racks (line 1 ends with 17 25 19 27 21 29 23 31), so **older gels with more than two strips must be read in that order**. Used tips are not noticed, much buffer stops the run half way,
and strips 13 to 18 can be chosen but are never loaded. The full list is in [the notes of the copy](../src/ot2/protocol/NOTES.md), what is better now in [those of the better protocol](../src/ot2/gels/NOTES.md).

## Where the numbers come from
- The printed parts, tubes, comb and gel: [notes](../src/plr_models/gel_parts/NOTES.md) and `spec.json` beside them.
- The OT-2: [notes](../src/plr_models/opentrons_ot2/NOTES.md) and `spec.json`. Its speeds: `src/ot2/speeds.py`.
- The tools for the models: [README](../src/plr_models/common/README.md). The look of the viewer: [README](../src/plr_look/README.md).
