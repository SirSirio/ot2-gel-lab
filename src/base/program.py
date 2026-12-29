"""What a program of this lab does in the terminal: Ctrl-C, a folder for each run, and the browser."""

import logging
import os
import pathlib
import signal
import subprocess
import sys
import time
import webbrowser

AGAIN = 75                              # the exit code of a run when the player pressed "Run again"
STOPPED = "\nStopped by Ctrl-C."
NO_BROWSER = "OT2_LAB_NO_BROWSER"       # environment variable

log = logging.getLogger(__name__)


def only_once(*_) -> None:
    """The first Ctrl-C ends the run. Later ones do nothing: they would only disturb the tidying up."""
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    raise KeyboardInterrupt


def new_folder(where: pathlib.Path, name: str) -> pathlib.Path:
    """A folder that did not exist before: 2026-12-26-1430-gel, or the same with -2 at the end."""
    first = where / f"{time.strftime('%Y-%m-%d-%H%M')}-{name}"
    folder, count = first, 1
    while True:
        try:
            folder.mkdir(parents=True)
            return folder
        except FileExistsError:
            count += 1
            folder = first.with_name(f"{first.name}-{count}")


def open_in_browser(url: str, text: str = "The lab is shown at") -> None:
    """Print the address, and open it in the player's browser. With the environment variable OT2_LAB_NO_BROWSER=1 only print it: for tests
    and for programs that must leave the player's browser alone. (Python's own BROWSER variable does not count on Windows.)

    On Windows we ask Explorer to open it. All that a run starts ends together with the run (processes.py), and a browser
    that we start ourselves would end with it. Tried out: Explorer starts the browser outside of our group of processes.
    """
    print(f"{text} {url}", flush=True)
    if os.environ.get(NO_BROWSER, "0") not in ("", "0"):
        return
    try:
        if sys.platform == "win32":
            explorer = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "explorer.exe")
            subprocess.Popen(f'"{explorer}" "{url}"')       # without the quotes it stumbles over a "=" in the address
        else:
            webbrowser.open(url)
    except OSError as error:
        log.warning("the browser could not be opened (%s). Please open the address yourself", error)
