# Loading gels, the better protocol

Read `load.py` first: it is the run, from top to bottom. `plan.py` works out before what goes where, `table.py` says where everything stands, `tips.py`
remembers the tips. The faithful copy of the original is in `../protocol`.

## Before a real robot
Nothing of this has run on one. Hand on the emergency stop, 2 strips, trays without gel, water with dye. In this order:
1. **The length of the tips.** What the Opentrons app has measured for the rack is not used here, because PyLabRobot gives the rack another name. All heights
   move by that amount. Take one tip, go over one well of the tray, and look how high it ends (`../protocol/NOTES.md` says more).
2. **Places that moved to the right**, because the racks are taken 31.94 mm apart, as they are drawn, and not 31.35: strips 3 and 4 by 0.6 mm, strip 5 by 1.1,
   strip 6 by 1.6, the buffer strip and the three tubes by 1.7. Does each tip go into the middle of its tube?
3. **Heights** are those of the original, also in the three tubes (8.1 to 8.2). Only for a ladder at the left it is 13.0: nobody has tried that. But the places are now up to 1.7 mm
   further to the right, and both together have never run.
4. **Empty nozzles.** While the tip is in ladder 1, one of them hangs 8 mm deep in the open tube of ladder 2, 1 mm beside its middle. While it is in the
   buffer, nozzle 8 comes on the rim of ladder 2, by the drawings. The owner: it may touch, and it was no harm. Look from the side.
5. **The front of line 2.** For the back halves of strips 3 and 4 the pipette stands 7 mm from the front end of its travel, and the empty nozzles hang before
   the gel. Is the way free there, also with the door closed?
6. **Mixing**, 1 mm over the lowest point, as the original. Is the colour even after 5 times, with 10 and with 30 µL in the tube? Do the tips draw air with 3 to 5 µL?
7. **A ladder at the left, with one tip on the 4th nozzle.** At the pick up the back nozzle stands 27 mm behind the rack in slot 10: is the way free there? Does the
   tip sit straight and tight, though the pipette presses with only one tip, in its middle? In the ladder tube three empty nozzles stand behind the tip, over the
   open lid of the tube: look from the side. And does the tip meet the first well?
8. **No air is drawn.** Does the whole sample come out? If a drop hangs: draw 1 µL of air before, and give it after the sample, as the original does. Then look for bubbles.

After an error or a stop the tips stay on the pipette. `main` says so and does not begin again before they are thrown away.

## Try it (nothing moves, nothing is sent anywhere)
```
.venv\Scripts\python -m src.ot2.gels --strips 6 --in-tube 10 --to-load 5
.venv\Scripts\python -m src.ot2.gels --strips 12 --ladder none --buffer in_samples
```
In a program:
```python
tips = Tips.load("runs/ot2/tips.json")
plan = make_plan(Choices(strips=6, in_tube=10, to_load=5), tips)
await main(robot, deck, plan, tips, say=print)
```

## The order in the gel
As the numbers on the racks: line 1 of a gel takes 1 to 24, line 2 takes 25 to 48, gel 2 goes on with 49 to 96. Odd numbers stand in the left strip of a
rack, even ones in the right one, 1 at the front. For that strips 3 and 4 are loaded in halves: the front halves end line 1, the back halves begin line 2.

**The original has another order after sample 16.** Line 1 ends with 17 25 19 27 21 29 23 31, and line 2 begins with 18 33 20 35. Gels with more than
two strips that were loaded with it must be read in that order.

## Ladders at both ends
Each line has two places for a ladder, and for each one chooses none, ladder 1 or ladder 2:
- **At the right end** (`ladders`), beside 24 and 48: a narrow well of its own. The comb has its narrow tooth there.
- **At the left end** (`ladders_start`), in the first well: "L/1" and "L/25" on the racks. The ladder takes the place of sample 1, 25, 49 or 73, and the tube with
  that number is not used. So a full gel has 48, 47 or 46 samples.

How the ladder at the left comes into the gel:
1. The strip is loaded as always, but with 7 tips, or the half strip with 3. The front nozzle has no tip, so the first well stays free.
2. The back tip of that column has stayed in the rack. Right after the strip it brings the ladder, straight from the big tube into the first well.

No tip more is needed: 8 for a strip and its ladder, 4 for a half. 12 strips take the 12 columns of slot 10.

**Why on the 4th nozzle?** A single tip normally hangs on the back nozzle. But the first well is far in front, and the pipette would have to stand further to the front
than it can go. With the tip on the front nozzle the others would stand in the tip rack of slot 10 while the tip is in the ladder tube. The 4th nozzle reaches both.
PyLabRobot takes tips only with nozzles at one end of the pipette, because the robot itself knows no other choice. But the robot goes where one sends its back
nozzle: sent 27 mm further back, its 4th nozzle meets the tip (`_pick_up_in_the_middle` in `../protocol/pipetting.py`). PyLabRobot still checks the way and keeps
its books.

A tip on the 4th nozzle needs empty spots in front of it and also behind it. So a half strip with a ladder gets a back half of a column (B to D, then A), and
the other halves make room for that. If a run is stopped between a strip and its ladder, that one tip stays in the rack and is not used any more.

## What is better than in the original
| In the original | Here |
|---|---|
| order not as on the racks after 16 | as on the racks |
| columns of tips always from column 1, whatever is left | each tip is remembered from run to run; too few: the run does not begin and says which rack |
| buffer strip: the run could stop half way, because the next filling did not fit into the tip | equal portions of at most 18 µL, nothing left over in the tip |
| buffer counted for what is loaded | counted for what is in the tube: one sixth of the mixture |
| 1 µL of air, drawn first so that the tip is never empty, and pushed into the well after each sample | no air. PyLabRobot sends `pushOut: 0`, and with that an emptied tip may draw again |
| ladders also on a gel without samples | only beside lines with samples; at most 5 µL: the narrow well holds about 6 |
| mistakes noticed half way | everything is checked before the robot moves, also each pick up |

## Numbers that are our choice
- **30 µL stay in the tube of buffer.** The tip goes down to its floor, so this is only a spare.
- **Mixing:** 5 times with half of the mixture, at most 18 µL, 1 mm over the lowest point. The owner decided it: more makes bubbles, and lower the tips push the
  strip down. Above 30 µL in the tube one stroke moves less than half, and there is a warning. Below 5 µL there is one, too, and below 3 the run does not begin: then
  the tips would draw air. What really is enough only dye can show.
- Spare in each tube of the buffer strip: 2 µL as in the original, 3 µL for 12 strips, because each dip takes a little away on the outside of the tip.
- 30 µL stay in a tube of ladder. If a ladder at the left comes from it, 60: there the tip stays 5 mm higher, and up to 52 are below it.
- A well holds about 11 µL (page of the maker of the comb). At most 10 are loaded, and 5 of a ladder: the owner's limits.

## The tips
`runs/ot2/tips.json`. A tip counts as used just before it is picked up, so also if the run is stopped in that moment. Whole strips take the next complete
column of slot 10. Half strips take the front half (E to H) of a column and then its back half: with 4 tips the other nozzles hang in front, and
nothing may stand there. Single tips come from slot 11, from the front to the back, beginning at column 12.

PyLabRobot looks roughly before each pick up whether something is in the way. How deep a nozzle sits in a tip has two numbers: 3.29 mm in PyLabRobot's own
rack, 8.25 in Opentrons' data of the pipette. With 8.25 it refuses the front tips of column 12, though the nozzles pass 9 mm above everything. A deck with
PyLabRobot's own rack never has that; `main` gives every rack the 3.29. The robot goes to the same places with both.

## For the page and the lab
`Plan.to_json()` is what the page draws (`for_page.py`). `read_choices({...})` takes the texts of the page; what is wrong comes back as a message at its field.
`in_lab.Gels(tips)` is the run for the 3D lab. Set `remember = True` only for the real run and not for the rehearsal: then the tips count as used.

## The proof
- `test_ot2_gels_load.py` follows every tip through all recorded commands and finds what is in each well at the end. It knows the racks only by their
  numbers and the places of their holes, not by this program. And it uses up racks in every possible series of runs, with PyLabRobot's checks on.
- What PyLabRobot sends ran in Opentrons' own engine: same places (0.001 mm), volumes and speeds, nothing refused (`ot2_protocol/replay_gels.py`).
- In the 3D lab nothing is touched, 2 to 12 strips, with and without buffer. Only the tips stand on the floor of the strip tubes, up to 0.9 mm lower than it
  is drawn, as the owner has calibrated it.
