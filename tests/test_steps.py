"""The list of steps, and the gate between two of them: play, one step, run to here. With a protocol of a few lines, and without a robot."""

import asyncio

import pytest

from src.base.steps import STEP, Planned
from src.ot2.panel import LabOfSteps, OwnSteps

FILE = "protocol.py"


class Clock:
    """It only notes whether it is paused; a held run must never go on in it."""

    def __init__(self):
        self.time, self.paused = 0.0, False

    def pause(self):
        self.paused = True


class Gated:
    """A protocol whose steps last until somebody lets them end, or not at all."""

    def __init__(self, plan=()):
        self.clock, self.done, self.fails, self.slow = Clock(), [], {}, {}
        self.steps = OwnSteps(LabOfSteps(self.clock), plan, [[] for _ in plan])

    async def work(self, text: str, source: str = "load(...)"):
        if text in self.slow:
            await self.slow[text].wait()
        self.clock.time += 10
        if text in self.fails:
            raise self.fails[text]
        self.done.append((text, STEP.get()))

    async def do(self, text: str, line: int = 1, name: str = "load"):
        await self.steps.do(name, self.work, (text, "load(...)"), {}, FILE, line)

    async def protocol(self, *texts):
        for line, text in enumerate(texts, 1):
            await self.do(text, line)

    def status(self) -> list[str]:
        return [step["status"] for step in self.steps.as_data()]

    async def until_held(self):
        for _ in range(4000):
            if self.clock.paused and self.steps.held:
                return
            await asyncio.sleep(0)
        raise AssertionError(f"it did not stop: {self.status()}")

    def goes_on(self):
        self.clock.paused = False


def planned(*texts) -> list[Planned]:
    """As a rehearsal gives them."""
    return [Planned("load(...)", text, "load", (text,), FILE, line, "load(...)") for line, text in enumerate(texts, 1)]


@pytest.fixture(autouse=True)
def quick_look(monkeypatch):
    monkeypatch.setattr("src.base.steps.LOOK", 0)


async def soon(awaitable):
    return await asyncio.wait_for(awaitable, 5)


async def test_the_steps_are_written_down_as_they_happen():
    g = Gated()
    await soon(g.protocol("strip 1", "strip 2"))
    first, second = g.steps.as_data()
    assert [first["text"], second["text"]] == ["strip 1", "strip 2"] and g.status() == ["done", "done"]
    assert (first["begin"], first["end"], second["begin"]) == (0, 10, 10) and not first["planned"] and first["line"] == 1


async def test_one_step_stops_between_two_steps_and_play_goes_on():
    g = Gated(planned("strip 1", "strip 2", "strip 3"))
    g.steps.one_step()
    run = asyncio.create_task(g.protocol("strip 1", "strip 2", "strip 3"))
    await g.until_held()
    assert g.status() == ["done", "waiting", "waiting"] and g.steps.as_data()[1]["next"]
    g.goes_on()
    g.steps.one_step()
    await g.until_held()
    assert g.status() == ["done", "done", "waiting"]
    g.goes_on()
    g.steps.play()
    await soon(run)
    assert g.status() == ["done"] * 3


async def test_step_in_the_middle_of_a_step_finishes_it():
    g = Gated()
    g.slow["strip 1"] = asyncio.Event()
    run = asyncio.create_task(g.protocol("strip 1", "strip 2"))
    while g.status() != ["running"]:
        await asyncio.sleep(0)
    g.steps.one_step()
    assert g.steps.stopping and not g.steps.held
    g.slow["strip 1"].set()
    await g.until_held()
    assert g.status() == ["done", "waiting"]
    g.steps.play()
    await soon(run)


async def test_run_to_here_stops_before_that_step():
    g = Gated(planned("strip 1", "strip 2", "strip 3"))
    third = g.steps.as_data()[2]["id"]
    g.steps.run_to(third)
    assert [step["target"] for step in g.steps.as_data()] == [False, False, True]
    run = asyncio.create_task(g.protocol("strip 1", "strip 2", "strip 3"))
    await g.until_held()
    assert g.status() == ["done", "done", "waiting"]
    for wrong in (third, g.steps.as_data()[0]["id"], 99, None, "x"):
        with pytest.raises(ValueError):
            g.steps.run_to(wrong)
    g.steps.play()
    await soon(run)


async def test_steps_that_differ_from_the_rehearsal_are_shown_as_they_are():
    g = Gated(planned("strip 1", "strip 2", "strip 3"))
    await soon(g.do("strip 1", 1))
    await soon(g.do("the ladder", 7))
    await soon(g.do("strip 3", 3))
    g.steps.finish()
    assert [(step["text"], step["status"], step["planned"]) for step in g.steps.as_data()] == [
        ("strip 1", "done", True), ("the ladder", "done", False), ("strip 2", "not_run", True), ("strip 3", "done", True)]


async def test_a_target_that_does_not_come_stops_at_the_next_step_and_says_so():
    g = Gated(planned("strip 1", "strip 2", "strip 3"))
    g.steps.run_to(g.steps.as_data()[1]["id"])

    async def another():
        await g.do("strip 1", 1)
        await g.do("strip 3", 3)
    run = asyncio.create_task(another())
    await g.until_held()
    assert g.steps.message == "Step 2 (strip 2) did not come. The protocol went on with step 3, so the lab stopped here."
    g.steps.play()
    await soon(run)
    assert g.steps.message == ""


async def test_a_target_that_never_comes_is_told_at_the_end():
    g = Gated(planned("strip 1", "strip 2"))
    g.steps.run_to(g.steps.as_data()[1]["id"])
    await soon(g.do("strip 1", 1))
    g.steps.finish()
    assert "Step 2 (strip 2) never came" in g.steps.message


async def test_a_failed_step_says_why_and_the_error_goes_up():
    g = Gated(planned("strip 1", "strip 2"))
    g.fails["strip 1"] = RuntimeError("no tip there")
    with pytest.raises(RuntimeError, match="no tip there"):
        await soon(g.protocol("strip 1", "strip 2"))
    g.steps.finish()
    assert g.status() == ["failed", "not_run"] and g.steps.as_data()[0]["problems"] == ["no tip there"]


async def test_whatever_a_step_does_knows_its_step():
    g = Gated()
    await soon(g.protocol("strip 1", "strip 2"))
    ids = [step["id"] for step in g.steps.as_data()]
    assert [step for _, step in g.done] == ids and STEP.get() is None
    g.steps.problem(ids[1], "a tip drew air")
    assert g.steps.as_data()[1]["status"] == "warning" and g.steps.as_data()[1]["problems"] == ["a tip drew air"]


async def test_the_small_commands_of_a_step_are_counted():
    g = Gated(planned("strip 1"))
    [one] = g.steps.as_data()
    g.steps.commands[one["id"]] = ["go there", "draw 5"]
    for text in ("go there", "draw 6", "come up"):
        g.steps.command(one["id"], text)
    [one] = g.steps.as_data()
    assert (one["commands"], one["at"]) == (["go there", "draw 6", "come up"], 2), "what really happens has the last word"
