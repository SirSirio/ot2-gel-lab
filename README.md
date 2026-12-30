# OT-2 Gel Lab

Loading PCR samples into agarose gels with an Opentrons OT-2 and self-made 3D printed parts, and a virtual lab in which one can watch it before a real robot does it. You say on a page how many strips you have, how much is in them, and which ladders you want. The page shows
which sample goes into which well. Then the simulated robot does exactly that in 3D, and stops if something would collide. Below it works [PyLabRobot](https://github.com/PyLabRobot/pylabrobot) 1.0 (beta), the open library that also drives real lab robots.

![The page on which one prepares a run, with the gel in the middle](docs/pictures/page.jpg)

![The simulated OT-2 loads a strip into the gel](docs/pictures/robot.jpg)

*Both pictures were made by this program. No real robot is connected, and none can be reached from here.*

## Start in five minutes

You need Windows, Python 3.10, Git, and a browser. In PowerShell, in the folder of this repository:

```powershell
py -3.10 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.\gel.cmd
```

The page opens. Press **Start**: after some seconds the 3D lab is there, and the robot begins by itself. Ctrl-C in the terminal ends everything. The whole guide: [docs/guide.md](docs/guide.md).

## What it does

- **2 to 12 full strips of 8 samples**, into one or two gels. The samples lie in the gel in the order of the numbers on the printed racks.
- **Loading buffer** is mixed in by the robot, or is in the samples already. How much follows from what is in each tube.
- **A ladder for each ladder well by itself**: none, ladder 1 or ladder 2, at both ends of each line.
- **Tips are remembered** from run to run. If there are too few, the run does not begin and says which rack to change.
- **Every run is tried out first**, in no time. If the pipette would hit something or draw air, the page says so.

There are two protocols. The first is a faithful copy of the original, with its mistakes (`.\gel.cmd original`). The second is the better one that the page uses. What differs, and why: [src/ot2/gels/NOTES.md](src/ot2/gels/NOTES.md).

## What is real, and what is an estimate

| | |
|---|---|
| The commands | PyLabRobot's own driver, unchanged. Its connection leads to a simulated robot, and not to a network |
| The printed parts | from the owner's own files for the printer, within 0.05 mm |
| The OT-2 | an own 3D model, from the maker's manual and open data; the height of the deck is measured in pictures (±3 mm). The backs and insides are partly guesses |
| Places in the original protocol | found by trying on a real OT-2. The better protocol keeps its heights, and takes the places of the racks from the drawings |
| Speeds | published by Opentrons. Short rests and homing upwards are estimates |
| Strips and 1.5 mL tubes | their brands are not known. The 1.5 mL tube is assumed to be an Eppendorf Safe-Lock, whose inside Opentrons has measured; the strips fit a data sheet of Brand at rim and depth, and their bottom is an estimate |
| Gel wells | from the maker's photo of the comb: about 11 µL |
| How liquids behave | very simple: mixing is perfect at once, nothing drips or sticks, and no gel runs |

**Neither of the two protocols in this repository has ever run on a real robot.** They were compared with each other and with Opentrons' own simulator and engine: same places, volumes and speeds. More: [docs/guide.md](docs/guide.md).

## The printed parts

Racks for two PCR strips each, with the numbers of the samples on them, a rack for the buffer strip and three 1.5 mL tubes, an adapter plate on which four racks stand, and an adapter for the gel casting stand. They were designed and printed by the owner of this repository.

Here they are as pictures for the 3D lab (`.glb`), drawn again with fewer triangles, and as numbers with their sources in [src/plr_models/gel_parts/spec.json](src/plr_models/gel_parts/spec.json). **The files for a printer are in [print/](print/README.md).** Strips, tubes, tips and
the casting stand (Embi Tec RunOne MultiCaster) are bought things and drawn from public data and from pictures.

## To a real OT-2

Nothing here connects to one, on purpose. What the step would be, and what a person must look at by hand before: [docs/real-robot.md](docs/real-robot.md). Read it before you try anything.

## How it was made

This project is developed together with an AI, Claude Code, also to understand it and to learn from it. A person designed and printed the parts, brought the original gel protocol, whose places were tried on a real OT-2, and made the decisions: what the program shall do, in which order the samples lie, how the page
works. The AI wrote nearly all of the code, the 3D models, the tests and the texts, and other fresh AIs looked for its mistakes. The tests are many, but only a real robot can show what they do not test.

What was decided and why: [docs/design.md](docs/design.md). How it came about: [docs/LOG.md](docs/LOG.md). Where it stands: [docs/HANDOFF.md](docs/HANDOFF.md).

## What is where

| Folder | What is in it |
|---|---|
| `print/` | the printed parts, as files for a 3D printer |
| `src/ot2/gels/` | the better protocol: the plan, the run, the memory of the tips |
| `src/ot2/protocol/` | the faithful copy of the original |
| `src/ot2/desk/` | the page that prepares a run, and its server |
| `src/ot2/` | the simulated robot, the check for collisions, the 3D lab |
| `src/plr_models/` | the 3D models of the OT-2 and of the parts, with their numbers, Blender scripts and notes |
| `src/plr_look/`, `src/base/` | the look of the 3D viewer, the run panel, the processes. Taken from a larger virtual lab of the same owner |
| `tests/` | the tests: `.venv\Scripts\python -m pytest` |

## Licence

MIT, see [LICENSE](LICENSE). What comes from others stands in [NOTICE](NOTICE). Opentrons, Embi Tec and other names belong to their owners; this project has nothing to do with them.
