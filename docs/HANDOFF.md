# Handoff: where the project stands

State of 2026-12-29. Begin here, then [design.md](design.md) for the decisions, [guide.md](guide.md) for the use. The rules of work are in [CLAUDE.md](../CLAUDE.md).

## What works
- **The page** (`.\gel.cmd`): choose strips, volumes, loading buffer and ladders; see every sample in its well; tick off the deck; press Start. The 3D lab opens in the same tab, and a button leads back.
- **The better protocol** (`src/ot2/gels/`): 2 to 12 full strips, in the order of the numbers on the racks. Tips are remembered from run to run.
- **The original protocol** (`.\gel.cmd original`): a faithful copy of the owner's version 013. Same places, volumes and speeds as in Opentrons' simulator, in every set of choices that was compared.
- **The 3D lab:** the robot takes the time of a real one, stops before a collision, and says when a tip draws air or liquid goes to a wrong place.

The owner has seen the page and the 3D lab, and likes both.

## What was never done
- **Nothing has run on a real robot.** What to look at first: [real-robot.md](real-robot.md).
- No real printer, tablet or screen reader was tried with the page.
- Only Windows.

## Open points, to discuss with the owner
1. **The air.** The original pushes 1 µL of air into the well after each sample, the better one keeps it in the tip. Was a bubble ever seen in the gel? Did a drop ever hang at the tip?
2. **The ladder at the left** hangs on the 4th nozzle, because the back one does not reach that well. Does one tip sit tight there? 60 µL of ladder must stay in a tube that is used for it, because the tip stays higher there. Is that acceptable?
3. **How much is loaded in practice?** A well holds about 11 µL (maker of the comb), the page warns above that.
4. **Mixing:** 5 times with 60 % at the bottom of the tube; the original 3 times, 1 mm higher. Only dye can show what is enough.
5. **Which strips and which 1.5 mL tubes** are used? Their insides are estimates.
6. **Does the pipette brush the ladder tubes in reality** at the tube of buffer? By the shapes the original does. The better one stays high there and needs 200 µL left in the tube.
7. **In the owner's film of the real robot** the pipette works with 6 tips and 2 empty nozzles. The protocol only has 8, 4 or 1. An older version?
8. **The files for the printer** are not in the repository. Others could only rebuild the parts with them. Shall they come in?

## Known and small
- Used tips in the trash look like a bright white bundle. Samples can hardly be seen in their tubes, so each tube has a coloured ring.
- With 12 strips and too few tips the deck list scrolls a little on a small screen.
- `src/plr_models/gel_parts/preview/deck.png` still shows two cut pieces of a strip that are gone from the model.
- PyLabRobot is one fixed commit of a beta. With a newer one some tests will say what has changed; some corrections of ours may then go out (`SteadyViewer` and `fresh_scene` in `src/base/front.py` say when).

## Next steps, only as suggestions
1. Go through the open points with the owner; 1, 3, 4 and 5 change numbers in `src/ot2/gels/plan.py`.
2. A dry first try on a real OT-2, with the list in [real-robot.md](real-robot.md): one tip over an empty tray, then 2 strips with dye.
3. After that: write down what was different, and let the lab show it so.
