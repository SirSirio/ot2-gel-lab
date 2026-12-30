"""The run in the 3D lab, in no time: nothing is touched that should not be, and what is in the gels at the end is what the plan has promised."""

import asyncio

import pytest

from src.ot2.clock import NoClock
from src.ot2.desk.loaded import in_the_gels as in_the_gels_now
from src.ot2.gels.for_page import short
from src.ot2.gels.in_lab import Gels
from src.ot2.gels.plan import Choices
from src.ot2.gels.table import wells_of
from src.ot2.gels.tips import Tips
from src.ot2.lab import Lab, rehearse

BOTH = {"1-1": "ladder_1", "1-2": "ladder_2", "2-1": "ladder_2", "2-2": "ladder_1"}
START = {"1-1": "ladder_2", "1-2": "ladder_2", "2-1": "none", "2-2": "ladder_1"}


BIG_TUBES = {"the tube of loading buffer", "the tube of ladder 1", "the tube of ladder 2"}


def try_out(choices, tips=None):
    gels = Gels(tips)
    done = asyncio.run(rehearse(gels, choices))
    plan = gels.plan(choices)
    assert not done.broken, done.broken
    assert done.collisions == [] and done.wrong == []
    assert done.lab.watch.checks > 20
    for said in done.findings:      # what is left: tips on the floor of their own tube, and what the owner's tried heights bring with them at the three big tubes
        for touch in said["touches"]:
            assert (touch.family, touch.how) == ("the tip on nozzle", "floor") or touch.kind == "near" or (touch.how == "brush" and touch.thing in BIG_TUBES), said["text"]
    assert [step.text for step in done.steps[1:]] == [short(step) for step in plan.steps]
    assert done.seconds == pytest.approx(plan.seconds, rel=0.05)
    return done, plan


def in_the_gels(done) -> dict[tuple, dict]:
    """(gel, line, well) -> what is in it; 25 is the ladder."""
    deck, vessels = done.lab.world.deck, done.lab.world.vessels
    return {(gel, line, number): vessels[well.name].liquids for gel in (1, 2) if deck.has_resource(f"gel{gel}") for line in (1, 2)
            for number, well in enumerate(wells_of(deck, gel, line), 1) if vessels[well.name].volume}


@pytest.mark.parametrize("choices", [Choices(ladders=BOTH), Choices(strips=12), Choices(strips=3, in_tube=5, to_load=6), Choices(in_tube=3, to_load=1),
                                     Choices(strips=9, ladders=BOTH, ladders_start=START)],
                         ids=["6-two-ladders", "12", "3-all-of-a-tube", "6-least-that-can-be-mixed", "9-ladders-at-both-ends"])
def test_nothing_is_touched_and_the_gels_hold_what_the_plan_says(choices):
    done, plan = try_out(choices)
    found = in_the_gels(done)
    expected = {(well["gel"], well["line"], well["well"]) for well in plan.to_json()["wells"] if well["sample"] or well["ladder"]}
    assert {place for place in found if place[2] < 25} == expected
    for (gel, line, number), liquids in found.items():
        if number == 25:
            assert liquids == {choices.ladder(gel, line): pytest.approx(plan.ladder_volume)}
        elif number == 1 and choices.start_ladder(gel, line) != "none":
            assert liquids == {choices.start_ladder(gel, line): pytest.approx(plan.ladder_volume)}
        else:
            kinds = {"sample" if liquid.startswith("sample") else liquid: volume for liquid, volume in liquids.items()}
            assert kinds == {"sample": pytest.approx(choices.to_load * 5 / 6), "buffer": pytest.approx(choices.to_load / 6)}


@pytest.mark.slow
@pytest.mark.parametrize("buffer", ["mix", "in_samples"])
@pytest.mark.parametrize("strips", range(2, 13))
def test_every_number_of_strips(strips, buffer):
    try_out(Choices(strips=strips, buffer=buffer, ladders=BOTH if strips % 2 else Choices().ladders))


@pytest.mark.slow
@pytest.mark.parametrize("buffer", ["mix", "in_samples"])
@pytest.mark.parametrize("strips", range(2, 13))
def test_every_number_of_strips_with_ladders_at_the_left(strips, buffer):
    try_out(Choices(strips=strips, buffer=buffer, ladders=BOTH, ladders_start=dict.fromkeys(BOTH, "ladder_1" if strips % 2 else "ladder_2")))


@pytest.mark.parametrize("buffer, ladders", [("mix", BOTH), ("in_samples", {})])
@pytest.mark.parametrize("strips", range(2, 13))
def test_a_rack_without_strips_does_not_come_onto_the_deck(strips, buffer, ladders):
    """Nobody carries an empty rack to the robot. The one for buffer and ladders is always there."""
    names = {thing.name for thing in Gels().deck(Choices(strips=strips, buffer=buffer, ladders=ladders)).get_all_children()}
    assert {name for name in names if name.startswith("rack_") and "holder" not in name} == {f"rack_{number}" for number in range(1, (strips + 1) // 2 + 1)}
    assert "buffer_rack" in names and "rack_holder_1" in names and ("rack_holder_2" in names) == (strips > 6)


def test_what_things_are_called_with_a_ladder_at_the_left():
    gels, choices = Gels(), Choices(strips=3, ladders={}, ladders_start={"1-2": "ladder_2"})
    deck = gels.deck(choices)
    well, tube = gels.wells[1, 2, 1], deck.get_resource("PCR_strip_3").get_item("D1").name
    assert gels.one(well) == "gel 1, line 2, well 1: ladder 2" and gels.one(tube) == "strip 3, tube 25: not used, a ladder takes its place"
    assert gels.in_table(well) == "gel 1, line 2, ladder in well 1" and gels.in_table(gels.wells[1, 2, 3]) == "gel 1, line 2, samples"
    assert gels.mark(tube) == "" and gels.one(gels.wells[1, 1, 1]) == "gel 1, line 1, well 1: sample 1"


def test_the_small_map_during_a_run_and_after_a_stop():
    """With a ladder at both ends of line 1, and then stopped just while the one at the left comes."""
    gels, choices, seen = Gels(), Choices(strips=2, ladders={"1-1": "ladder_1"}, ladders_start={"1-1": "ladder_2"}), []
    lab, plan = Lab(gels, choices, NoClock(), check=False), gels.plan(choices)
    lab.say = lambda text: seen.append(in_the_gels_now(lab, plan))
    asyncio.run(lab.run())
    by_step = dict(zip([(step.kind, step.at) for step in plan.steps] + ["end"], seen))
    assert by_step["ladder", "start"]["text"] == "In the gel: the ladder of gel 1, line 1 and samples 3 to 15, only odd numbers."
    end = by_step["end"]
    assert end["sure"]["ladders_start"] == [[1, 1]] and [1, 1, 1] not in end["sure"]["wells"] and len(end["sure"]["wells"]) == 15
    assert end["text"] == ("In the gel: the ladder at the right end of gel 1, line 1, the ladder in the first well of gel 1, line 1 and samples 2 to 16.")

    lab = Lab(gels, choices, NoClock(), check=False)
    ladder = next(step for step in plan.steps if step.at == "start")

    async def stopped():
        task = asyncio.create_task(lab.run())
        lab.say = lambda text: setattr(lab.machine, "say", lambda command: task.cancel()) if text == ladder.text else None
        with pytest.raises(asyncio.CancelledError):
            await task
    asyncio.run(stopped())
    now = in_the_gels_now(lab, plan)
    assert now["unsure"] == {"wells": [], "ladders": [], "ladders_start": [[1, 1]]} and len(now["sure"]["wells"]) == 7


def test_deep_in_a_ladder_tube_the_nozzles_behind_would_touch_its_lid(monkeypatch):
    """So the check sees it, and the place for the 4th nozzle in table.py is needed."""
    monkeypatch.setattr("src.ot2.gels.table.NOZZLE_4_ASIDE", 0)
    monkeypatch.setattr("src.ot2.gels.table.NOZZLE_4_HEIGHT", 10.5)
    done = asyncio.run(rehearse(Gels(), Choices(strips=2, ladders_start={"1-1": "ladder_1"})))
    brushed = [touch for said in done.findings for touch in said["touches"] if touch.thing == "the tube of ladder 1"]
    assert {touch.part for touch in brushed} >= {"nozzle 2", "nozzle 3"}


def test_racks_that_were_used_before():
    """A stopped run has left a back half in column 1 and a front half in column 2; single tips are left from B12 on."""
    gone = Tips({10: {"E1", "F1", "G1", "H1", "A2", "B2", "C2", "D2"}, 11: {f"{row}12" for row in "CDEFGH"}})
    done, plan = try_out(Choices(strips=4), gone)
    assert plan.to_json()["tips"]["10"]["now"][16:24] == ["A1", "B1", "C1", "D1", "E2", "F2", "G2", "H2"]
    assert plan.to_json()["tips"]["11"]["now"] == ["B12", "A12", "H11"]
    assert gone.gone(10) == ["A2", "B2", "C2", "D2", "E1", "F1", "G1", "H1"]        # a rehearsal uses no tips


def test_deep_in_the_tube_of_buffer_a_nozzle_brushes_the_tube_of_ladder_2_and_the_run_goes_on():
    """The height is the one that the owner has tried. By the drawings nozzle 8 comes on the rim there: that is said, and stops nothing."""
    done, _ = try_out(Choices(ladders=BOTH))
    brushed = {(touch.part, touch.thing) for said in done.findings for touch in said["touches"] if touch.how == "brush"}
    assert ("nozzle 8", "the tube of ladder 2") in brushed


def test_the_same_nozzle_deep_in_a_strip_would_still_be_a_collision(monkeypatch):
    """Only what the owner has tried is excused."""
    monkeypatch.setattr("src.ot2.gels.table.BUFFER_HEIGHT", 2.0)
    assert asyncio.run(rehearse(Gels(), Choices(ladders=BOTH))).collisions
