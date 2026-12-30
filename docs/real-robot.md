# From the simulation to a real OT-2

**Nothing of this has been done.** Neither protocol of this repository has run on a real robot. This page says what the step would be, and what a person must look at first. A robot can break tips, parts and fingers: somebody stands beside it,
with a hand on the emergency stop, for the whole first run.

## What changes in the program

The protocol is ordinary PyLabRobot. `main` in [src/ot2/gels/load.py](../src/ot2/gels/load.py) takes a robot, a deck, a plan and the memory of the tips. In the lab the robot has a simulated connection. A real one gets the address of the machine in its place:

```python
import asyncio

from pylabrobot.opentrons import OT2

from src.ot2.gels.in_lab import Gels
from src.ot2.gels.load import main
from src.ot2.gels.plan import Choices, make_plan
from src.ot2.gels.tips import Tips

ADDRESS = "the address of your robot"
TIPS = "runs/ot2/tips-real.json"                # a memory of its own: the racks in the simulation are other ones


async def first_try():
    choices, tips = Choices(strips=2, in_tube=10, to_load=5), Tips.load(TIPS)
    deck = Gels(tips).deck(choices)             # the racks, tubes and gels, with as much liquid as the plan needs
    robot = OT2(ADDRESS, deck=deck)
    await robot.setup()                         # this alone lets the robot move: it finds its zero
    await main(robot, deck, make_plan(choices, tips), tips)


asyncio.run(first_try())
```

A test runs these lines with a recorder in place of the robot, so we know only that they fit together. The script is not a part of the program, on purpose: whoever wants it should have read this page.

## Before the first run

By hand, with the robot off or standing still:

1. Do the printed parts stand flat, in the slots that the page shows? Racks for strips in 7 and 8, tips in 10 and 11, gels in 1 and 2.
2. Is a P20 8-channel GEN2 on the **left** mount? Are there full tip racks of the kind "Opentrons 96 Filter Tip Rack 20 µL"?
3. Take trays **without gel**, and water with dye in place of samples, buffer and ladders.

Then with the robot, slowly, one thing at a time. The full list with the reasons stands at the top of [src/ot2/gels/NOTES.md](../src/ot2/gels/NOTES.md). The heaviest points:

1. **The length of the tips.** The calibration of the Opentrons app for the tip rack is not used, because PyLabRobot gives the rack another name. All heights move by that amount. Take one tip, go over one well of the empty tray, and look how high it ends.
2. **The places of the racks.** Here they are 31.94 mm apart, as drawn. The original has 31.35, found by trying on the robot. The heights are those of the original. This mix has never run: does each tip go into the middle of its tube, and does it end at its floor without pushing hard?
3. **Empty nozzles** beside the tubes of ladder and buffer: look from the side. By the drawings nozzle 8 comes on the rim of the ladder 2 tube while the tip is in the buffer. With the original that was no harm, 1.7 mm further to the left.
4. **The ladder at the left** hangs on the 4th nozzle. Does the tip sit straight and tight? Is the way behind the rack in slot 10 free?
5. **The front of line 2:** the pipette stands 7 mm from the end of its travel. Is the way free, also with the door closed?
6. **No air is drawn**, and so nothing pushes the last drop out, as the original did. Does the whole sample come out?

## If something stops

The tips stay on the pipette, and it stays where it is, perhaps in a tube. `await robot.home()` goes up first; then throw the tips away with `await robot.left_pipette.discard_tips(allow_nonzero_volume=True)`. Do not go on in the middle: begin again with fresh strips.
