"""The documents show real files, real commands and lines that run. These tests notice when the code moves on without them."""

import asyncio
import re
import shlex
import subprocess

import pytest

from src.ot2.__main__ import read_arguments
from src.ot2.protocols import PROTOCOLS
from src.ot2.protocol.recorder import recorded_ot2
from tests.conftest import ROOT

PAGES = [page for page in (*ROOT.glob("*.md"), *(ROOT / "docs").rglob("*.md"), *(ROOT / "src").rglob("*.md"))]
LINK = re.compile(r"\]\((?!https?:|#)([^)\s]+)\)")
LINKS = [(page.relative_to(ROOT).as_posix(), link) for page in PAGES for link in LINK.findall(page.read_text(encoding="utf-8"))]
COMMAND = re.compile(r"python -m src\.ot2 (run|list)([^`#\n]*)")
COMMANDS = {(kind + more).strip() for page in PAGES for kind, more in COMMAND.findall(page.read_text(encoding="utf-8"))}
# Shown to the world: no address of a computer or a person. (`C:/Program Files` is where Chrome is looked for.)
PRIVATE = re.compile(r"[A-Za-z]:[\\/](?!/|Program Files|Windows)\w[\w .&-]*[\\/]|[\\/]Users[\\/]\w|[\w.+-]+@[\w-]+\.(?!com/PyLab)[a-z]{2,3}\b")


@pytest.mark.parametrize("page, link", LINKS)
def test_every_link_leads_somewhere(page, link):
    assert ((ROOT / page).parent / link.split("#")[0]).exists()


def test_the_documents_are_found_from_the_readme():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert all(f"docs/{page.name}" in readme for page in (ROOT / "docs").glob("*.md"))


@pytest.mark.parametrize("command", sorted(COMMANDS))
def test_every_command_is_accepted(command):
    protocols = {name: kind() for name, kind in PROTOCOLS.items()}
    wanted = read_arguments(shlex.split(command), protocols)        # a wrong one ends in SystemExit
    if wanted.command == "run":
        protocols[wanted.protocol].choose(wanted)


async def test_the_lines_for_a_real_robot_fit_together(monkeypatch, tmp_path):
    """With the recorder in place of the robot. That it is right on a real one, no test can say."""
    text = (ROOT / "docs" / "real-robot.md").read_text(encoding="utf-8")
    [code] = re.findall(r"^```python\n(.*?)^```$", text, re.DOTALL | re.MULTILINE)
    assert code.rstrip().endswith("asyncio.run(first_try())") and "192." not in code
    names = {"__name__": "example"}
    exec(code.replace("asyncio.run(first_try())", ""), names)
    made = []

    class Recorded:
        """`OT2(ADDRESS, deck=deck)` and `setup()`, as the lines call them."""

        def __init__(self, address, deck):
            assert address == names["ADDRESS"]
            self.deck, self.real = deck, None

        async def setup(self):
            self.real, self.recorder = await recorded_ot2(self.deck)
            made.append(self.recorder)

        def __getattr__(self, name):
            return getattr(self.real, name)
    names.update(OT2=Recorded, TIPS=str(tmp_path / "tips.json"))
    await asyncio.wait_for(names["first_try"](), 60)
    kinds = [step[0] for step in made[0].steps]
    assert kinds.count("pick_up") == kinds.count("drop") > 3 and "aspirate" in kinds


def test_nothing_private_is_in_the_repository():
    """This repository is public. Looks through every text file that git knows or would take."""
    listed = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if listed.returncode:
        pytest.skip("no git here")
    found = []
    for name in listed.stdout.splitlines():
        file = ROOT / name
        if file.suffix.lower() in (".jpg", ".png", ".glb", ".npz") or not file.is_file():
            continue
        found += [(name, match.group()) for match in PRIVATE.finditer(file.read_text(encoding="utf-8", errors="replace"))]
    assert not found
