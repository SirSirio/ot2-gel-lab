"""The page of PyLabRobot's 3D viewer with our red boxes and text. A real browser was used by hand; here only what is served."""

import asyncio
import json
import urllib.error
import urllib.request

import pytest
from pylabrobot.resources import Coordinate, Resource
from pylabrobot.visualizer3D import Viewer3D

from src.base.findings import Allowed, Box, Finding
from src.base.viewer import LANDMARKS, STATIC, CollisionView
from tests.conftest import free_port

HIT = Finding("collision", "the ejector", "<b>rack</b>", (451, 50, 50), depth=3, gap=0, when=0.4, stop=0.3,
              boxes=(Box("the ejector", 451, 50, 50, (100, 100, 100)), Box("<b>rack</b>", 525, 50, 50, (50, 100, 100))))


@pytest.fixture
async def view(capsys):
    tree = Resource("room", 2000, 1000, 1000)
    tree.location = Coordinate.zero()
    view = CollisionView(Viewer3D(tree, fs_port=free_port(), ws_port=free_port(), open_browser=False))
    await view.start()
    view.found = [HIT]
    yield view
    await view.stop()


async def get(view, path, **headers) -> tuple[int, str, str]:
    def ask():
        request = urllib.request.Request(view.url.split("/#")[0] + path, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=5) as answer:
                return answer.status, answer.headers["Content-Type"], answer.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            return error.code, "", ""
    return await asyncio.to_thread(ask)


async def test_the_page_is_pylabrobots_own_with_two_lines_more(view):
    status, _, page = await get(view, "/")
    assert status == 200 and '<script type="module" src="/collisions/collisions.js"></script>' in page
    plain = page.replace('<script type="module" src="/collisions/collisions.js"></script>\n', "").replace(
        '<link rel="stylesheet" href="/collisions/collisions.css">\n', "")
    assert "collisions" not in plain and "{{ ws_port }}" not in plain
    assert view.url.endswith(f"#token={view.viewer.token}") and str(view.viewer.fs_port) not in view.url
    for path in ("/app.js", "/collisions/collisions.js", "/collisions/collisions.css"):
        assert (await get(view, path))[0] == 200, path


async def test_the_findings_are_told_as_data(view):
    status, kind, text = await get(view, "/collisions/findings.json")
    [found] = json.loads(text)
    assert status == 200 and kind.startswith("application/json")
    assert found["kind"] == "collision" and found["text"] == "the ejector would hit <b>rack</b> at x 451, y 50, height 50 mm"
    part, thing = found["boxes"]
    assert part["middle"] == [451, 50, 50] and thing["size"] == [50, 100, 100] and found["mover"] == "pipette" and found["step"] is None
    view.say, view.step_of = (lambda finding: "in our words"), (lambda finding: 7)
    [found] = json.loads((await get(view, "/collisions/findings.json"))[2])
    assert (found["text"], found["step"]) == ("in our words", 7)


async def test_foreign_names_and_other_files_are_refused(view):
    assert (await get(view, "/", Host="evil.example"))[0] == 403
    assert (await get(view, "/collisions/../viewer.py"))[0] == 404
    assert (await get(view, "/no_such_file.js"))[0] == 404


async def test_the_landmarks_are_still_in_pylabrobots_page(view):
    """Our script uses these names of PyLabRobot's page. If an update changes them, this fails and not the page."""
    script = (STATIC / "collisions.js").read_text(encoding="utf-8")
    for path, names in LANDMARKS.items():
        text = (await get(view, path))[2]
        for name in names:
            assert name in text, (path, name)
            assert name.split()[-1].strip('"=') in script or path == "/", name


def test_a_contact_that_is_meant_counts_only_for_its_parts():
    rule = Allowed("the tube", frozenset({"nozzle 5"}), 8.5, why="hangs beside it")
    assert rule.fits("nozzle 5", "the tube") and not rule.fits("nozzle 6", "the tube") and not rule.fits("nozzle 5", "the rack")
