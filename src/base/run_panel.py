"""The run panel in PyLabRobot's 3D viewer: Play, Step and Speed in the top bar, and the list of steps beside the tools on the left.

    view.add(run_panel(desk, steps, again, about))

It only shows what the program says, and sends what the player presses. Everything is decided in the program (src/ot2/panel.py and steps.py),
so a page that sleeps or is closed changes nothing. The page itself: run.js and info.js in static/.
"""

from pathlib import Path

from .front import Addon

STATIC = Path(__file__).parent / "static"

PICK = "export function pick(event) {"      # in PyLabRobot's tools.js: what a click takes
# When PyLabRobot has filled its window about a thing, static/info.js puts the words for lab people in front.
INFO = """  panel.querySelector(".uml-close-btn").addEventListener("click", clearSelection);"""
INFO_FOR_PEOPLE = INFO + """
  const names = [];
  for (let at = index; at >= 0; at = world.parentOf[at]) names.push(world.names[at]);
  window.labInfo?.(panel, names);"""


def run_panel(page, steps, again, about, words: dict | None = None) -> Addon:
    """`page` knows how to start, pause and change the speed: `Desk` in src/ot2/panel.py. `again(speed)` starts the same command once more after
    the end, or says why not. `about(state)` says what the info window shows, and `words` are sentences in place of those in run.js (WORDS there)."""
    def state() -> dict:
        now = page.short_state()
        if now["run"] == "running":
            now["run"] = "paused" if now["paused"] else "stepping" if steps.stopping else "running"
        return {**now, "steps": steps.as_data(), "note": steps.note, "ending": steps.ending, "message": steps.message or now["message"], "address": page.viewer_url,
                **({"words": words} if words else {})}

    def order(wanted: dict) -> dict:
        return {"problem": again(page.short_state()["speed"]) if wanted.get("type") == "again" else page.order_from_a_thread(wanted)}
    return Addon("run", STATIC, {"state.json": state, "about.json": lambda: about(page.last_state)}, order, changes={"/panel.js": (INFO, INFO_FOR_PEOPLE)})
