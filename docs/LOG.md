# Log

Short: what was done, what surprised us, what was wrong. Newest at the end.

## 2026-12-28: the first version
The gel lab began as a part of a larger virtual lab of the same owner, which has its machines in PyLabRobot's 3D viewer. Four pieces were built side by side: the OT-2 as a 3D model, the printed parts, the original protocol in PyLabRobot, and the simulated robot. Each one was
looked at by a fresh critic, and then worked through a second time.

- The copy of the original does the same as the original in Opentrons' simulator: 56 sets of choices, no difference.
- Surprising: the strip places in the original are a grid of 31.35 mm, and the printed racks stand 31.94 mm apart. The parts were right; it worked because the tip slides down the tube.
- Wrong on our side: the comb of the gel was drawn with 25 equal teeth. It has 24 and a narrow one for the ladder.

## 2026-12-29: the better protocol and the page
- Surprising: the numbers on the racks show an order in the gel that the original keeps only for the first 16 samples.
- Three proposals for the page were drawn; the one with the gel in the middle was built.
- Found by the critics and repaired: the first page after a start stayed white (depth and colour picture had different samples); a run from a used tip rack stopped half way; Start could wait for ever if a choice was changed right after the page had opened.
- The ladder can be chosen for each ladder well. At first the ladder at the left went through the empty tube of the strip, because we had said that no single tip reaches the first well. That was wrong: on the 4th nozzle one does. Now it goes straight from its tube into the gel.
- What PyLabRobot sends for the better protocol ran in Opentrons' own engine: same places, volumes and speeds, nothing refused.

## 2026-12-29: a repository of its own
Everything that the gel lab needs was taken out of the larger lab, in the state in which it worked there. The shared parts became `src/base` (processes, run panel, reports) and `src/plr_look` (the look of the viewer), without what only the larger lab uses.

- Wrong on the way, found by looking for old names: the list of files that are read before the first Start still named folders that are not here any more. It would not have failed, only made the first Start slow again.

## 2026-12-30: the open points, one by one with the owner
All eight were decided and built: no air, heights as in the original, mixing with half, 5 µL into a well and at most 10, ladders at most 5, Eppendorf assumed, the files for the printer in `print/`.

- Surprising: the 1 µL of air in the original was no air gap against drops. It kept the tip from being empty, because Opentrons then refuses to draw at a coordinate. Repeated in its simulator: with the air it runs, without it stops. What PyLabRobot sends runs without.
- The 1.5 mL tube that we had estimated fits Opentrons' measured Eppendorf tube within 0.15 mm, up to 200 µL. So no model had to be built again.
- No inside of Eppendorf's PCR strips is published. Our strip fits Brand's data sheet at rim and depth. At the bottom the liquid stands lower in ours than in both other shapes that we found,
  so the lab is on the careful side: there a tip draws air sooner than it would in those.
- Wrong on the way: with 2 µL in a tube the plan said "ready", and then the trial run refused, because the tips drew air while they mixed. Now the page says at that field that the robot mixes from 3 µL on.
- One file for the printer held only a finished print job and no shape. The one in `print/` is the earlier file of the same part, with the sizes that the 3D model has.
- The new protocol ran in Opentrons' own engine: 25 sets of choices, nothing refused, no difference.
- The owner tried it in the 3D lab: "Works super good". One wish, built: racks without strips do not stand on the deck any more, in 3D and in the small picture of the deck.
