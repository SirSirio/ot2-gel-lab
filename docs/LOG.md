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
