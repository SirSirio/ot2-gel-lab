# OT-2 Gel Lab: rules for every task

Where the project stands: `docs/HANDOFF.md`. What was decided and why: `docs/design.md`.
**This file is public, like the whole repository.** "The owner" is the person whose repository, printed parts and original protocol these are.

## What it is
1. A page on which one prepares a gel run: strips, volumes, loading buffer, ladders. It shows which sample goes into which well.
2. A protocol in PyLabRobot 1.0 that loads PCR samples from strips into agarose gels, with a P20 8-channel on an Opentrons OT-2 and 3D printed parts.
3. A faithful copy of the owner's original protocol beside it, with its mistakes.
4. A virtual lab: a simulated OT-2 does exactly that in PyLabRobot's 3D viewer, with a check for collisions.
5. Nothing has run on a real robot yet, and nothing here connects to one.

## Start and test
```powershell
.\gel.cmd                                               # the page
.\gel.cmd original                                      # the original protocol in the 3D lab
.venv\Scripts\python -m src.ot2 run gels --strips 6     # without a picture: steps, collisions, what is where at the end
.venv\Scripts\python -m pytest                          # the tests, some minutes
.venv\Scripts\python -m pytest -m slow                  # the long ones
```
The environment is made as the README says: Python 3.10, `requirements.txt`. Windows only (`src/base/processes.py`). Some tests need Node.js or Chrome and are skipped without.

## Where what is
| | |
|---|---|
| `src/ot2/gels/` | the better protocol. `plan.py` works out everything before, `load.py` is the run, `tips.py` the memory of the tips. Read `NOTES.md` there first |
| `src/ot2/protocol/` | the copy of the original. **It stays as it is, mistakes included** |
| `src/ot2/desk/` | the page (`page/`) and its server. The page only draws; all numbers come from `plan.py` |
| `src/ot2/` | the lab: `lab.py`, `machine.py`, `robot.py`, `world.py`, `clearance.py`, `show.py`; what each is for stands at the end of `docs/guide.md` |
| `print/` | the printed parts, as files for a 3D printer |
| `src/plr_models/` | 3D models: `spec.json` (numbers with sources), `build.py` (Blender), `NOTES.md`, `resource.py` |
| `src/plr_look/`, `src/base/` | look of the 3D viewer; run panel, processes, reports. They come from a larger virtual lab of the owner |

## Never assume that code is right: test it
This holds for all code: PyLabRobot, anything from GitHub, examples in documentation, ours, and code written by an AI. That it is published or merged does not prove that it works.

Before we build on a function of somebody else:
1. Read it, with what it calls. Read downloaded code before running it.
2. Run it without a machine, and look at what would be sent (`src/ot2/protocol/recorder.py` writes that down), not only at "no error".
3. Try more than the normal case: `3`, `3.0`, `2.5`, zero, the limits and just beyond them, empty, twice, in the wrong order.
4. When it fails half way: what has the robot been told already, and in which state does it stay?
5. Compare with the maker's manual or another independent source. Passing tests show only what they test.

If something looks wrong: repeat it with the smallest script, ask whether it is meant so, look whether it is known. Do not walk past it, and do not quietly work around it. Tell the owner in plain words what happens and why it matters on a real robot.
Say how it was found ("without a robot, by running the code"), so that nobody thinks it was tried on a real one. **Report or post nothing outside without the owner's yes.**

## Rules of work
- **Never connect to a real robot without the owner's word**, given for this one time.
- **Physics counts.** Nothing goes through something else, nothing floats, liquid does not appear or vanish. A picture that a real robot could not make is a mistake.
- **Things are shown whole**, from where a person could stand. Nothing is cut open in the normal views.
- **Real sources, no invented sizes.** Each number says where it comes from: published, code, measured, estimate. What is a guess is called a guess.
- The old protocol, its records in `tests/ot2_protocol/original/` and the owner's calibrated points are not "corrected". Changes go into the better protocol.
- **Shapes and pages:** the first version is a draft. Then somebody fresh looks for faults, then a second full pass. Look at pictures, not only at numbers.
- **Test before saying "done".** Say what was tested and what was not. After a changed 3D model: `python -m src.ot2.shapes`, or the collision check knows the old shape.
- A change of what the program does for people (order of samples, volumes, page) is the owner's decision: say what you recommend, and wait.
- After a piece of work: `docs/HANDOFF.md` up to date, one entry in `docs/LOG.md`, a decision in `docs/design.md`.

## What must never get into this repository
Names of institutions or companies where the work was done, e-mail addresses, local paths, own photos and films, files and pictures of others.
Only with the owner's word: the Fusion files of the printed parts and the original protocol file. (The files for the printer came in with it, on 2026-12-30: `print/`, without account number.) All of these may lie in `private/`, which git ignores.
Look at `git diff --cached` before each commit. Commit and push only when the owner asks.
