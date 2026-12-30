# Handoff: where the project stands

State of 2026-12-30. Begin here, then [design.md](design.md) for the decisions, [guide.md](guide.md) for the use. The rules of work are in [CLAUDE.md](../CLAUDE.md).

## What works
- **The page** (`.\gel.cmd`): choose strips, volumes, loading buffer and ladders; see every sample in its well; tick off the deck; press Start. The 3D lab opens in the same tab, and a button leads back.
- **The better protocol** (`src/ot2/gels/`): 2 to 12 full strips, in the order of the numbers on the racks. Tips are remembered from run to run.
- **The original protocol** (`.\gel.cmd original`): a faithful copy of the owner's version 013. Same places, volumes and speeds as in Opentrons' simulator, in every set of choices that was compared.
- **The 3D lab:** the robot takes the time of a real one, stops before a collision, and says when a tip draws air or liquid goes to a wrong place.

The owner has seen the page and the 3D lab, and likes both.

## What was never done
- **Nothing has run on a real robot.** The owner has no robot to try it on any more. For whoever has one: [real-robot.md](real-robot.md).
- No real printer, tablet or screen reader was tried with the page.
- Only Windows.

## Open points
The eight of 2026-12-29 were gone through with the owner on 2026-12-30, and are built: see [design.md](design.md). What only a real robot can answer:
1. **The mix of places was never tried:** the heights are the owner's tested ones, the places from left to right are the drawn ones, up to 1.7 mm beside the tested ones.
2. **One tip on the 4th nozzle,** for a ladder in the first well: does it sit straight and tight?
3. **The last drop:** no air is drawn any more, so nothing pushes it out. Does a drop hang at the tip?
4. **Mixing** with half of the volume, 5 times: is the colour even?

## Known and small
- Used tips in the trash look like a bright white bundle. Samples can hardly be seen in their tubes, so each tube has a coloured ring.
- With 12 strips and too few tips the deck list scrolls a little on a small screen.
- `src/plr_models/gel_parts/preview/deck.png` still shows two cut pieces of a strip that are gone from the model.
- PyLabRobot is one fixed commit of a beta. With a newer one some tests will say what has changed; some corrections of ours may then go out (`SteadyViewer` and `fresh_scene` in `src/base/front.py` say when).

## Next steps, only as suggestions
1. Whoever has an OT-2: a dry first try, with the list in [real-robot.md](real-robot.md): one tip over an empty tray, then 2 strips with dye.
2. After that: write down what was different, and let the lab show it so.
