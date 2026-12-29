"""The protocol as a list of steps, for the run panel: what is done, what comes next, and a stop between two steps.

    steps = OwnSteps(lab, rehearsal.steps)              # src/ot2/panel.py
    await steps.do(name, call, arguments, more, file, line)
    steps.one_step()                                    # from the panel: do one step, then stop

A step is one call of the protocol. A protocol is free Python, so nobody can read its steps from the file. The list comes from a rehearsal
(`rehearse` in src/ot2/lab.py). What really happens has the last word, see `_find`: a step with other numbers takes the real ones, a call
that the rehearsal did not have is put in, and a step that never came is "not run".

A stop is always between two steps. The next one waits in `_gate`, and when nothing else moves the lab clock is paused.
Going back is not possible: liquids have really moved.
"""

import asyncio
import contextvars
import inspect
import itertools
from dataclasses import dataclass, field

LOOK = 0.05         # real seconds between two looks whether everything stands still, while a stop is wanted
STEP: contextvars.ContextVar[int | None] = contextvars.ContextVar("step", default=None)     # also in all tasks that a step starts


@dataclass
class Planned:
    """A step as the rehearsal saw it."""
    call: str                               # as it stands in the protocol
    text: str                               # in plain words
    name: str                               # of the function
    words: tuple[str, ...] = ()             # its values that are words
    file: str = ""                          # the line of the protocol
    line: int = 0
    source: str = ""
    trouble: str = ""                       # the rehearsal stopped in this step, and why


@dataclass
class Step(Planned):
    id: int = 0                             # stays the same, also if another step is put in before it
    planned: bool = False                   # the rehearsal had it
    status: str = "waiting"                 # running, done, failed, stopped, not_run
    begin: float | None = None              # lab seconds
    end: float | None = None
    problems: list[str] = field(default_factory=list)
    task: asyncio.Task | None = None


class Steps:
    """`planned`: the steps of a rehearsal, or nothing."""

    def __init__(self, lab, planned: list[Planned] = (), note: str = "", ending: str = ""):
        self.note, self.ending = note, ending       # for the panel: above and below the list
        self.message = ""                   # why the lab stopped somewhere else than it was told, or did not stop
        self.lab, self._ids = lab, itertools.count(1)
        self.all = [Step(**vars(step), id=next(self._ids), planned=True) for step in planned]
        self._last = 0                      # so many places of the list are used up: a new step comes after them
        self._open = True                   # may the next step begin?
        self._ticket = False                # one may, as soon as it comes
        self._stop_before: int | None = None
        self._at_gate: list[tuple[Step, asyncio.Event]] = []
        self._looking: asyncio.Task | None = None

    # ---- what the player wants. Whoever calls this also lets the clock go on

    def play(self) -> None:
        """Go on, without a stop. A target of `run_to` is forgotten."""
        self.message = ""
        self._stop_before, self._ticket, self._open = None, False, True
        self._let_go(len(self._at_gate))

    def one_step(self) -> None:
        """Finish what runs now. If nothing runs, do the next step. Then stop."""
        self.message = ""
        self._stop_before, self._ticket, self._open = None, False, False
        if not self._something_moves():
            self._ticket = not self._at_gate
            self._let_go(1)
        self._look_until_still()

    def run_to(self, id: int) -> None:
        """Stop before this step. ValueError if it has begun already, or is the next one."""
        step = next((step for step in self.all if step.id == id), None)
        if step is None or step.status != "waiting":
            raise ValueError("only a later step can be a target: the lab cannot go back")
        if any(step is waiting for waiting, _ in self._at_gate) and not self._something_moves():
            raise ValueError("the lab stands in front of this step already")
        self.message = ""
        self._stop_before, self._ticket, self._open = step.id, False, True
        self._at_gate.sort(key=lambda pair: pair[0] is step)            # the target is the last one, and stays
        self._let_go(sum(waiting is not step for waiting, _ in self._at_gate))

    def finish(self) -> None:
        """The protocol is over."""
        never = self._named(self._stop_before) + " never came, so the lab did not stop there." if self._stop_before else ""
        for step in self.all:
            if step.status == "waiting":
                step.status = "not_run"
        self.play()
        self.message = never

    # ---- for the panel

    @property
    def held(self) -> bool:
        """Does the lab stand between two steps?"""
        return not self._open and not self._ticket and not self._something_moves()

    @property
    def stopping(self) -> bool:
        """Will it stop after what runs now?"""
        return not self._open and not self.held

    def as_data(self) -> list[dict]:
        next_ones = [step for step, _ in self._at_gate]
        return [{"id": step.id, "call": step.call, "text": step.text, "planned": step.planned, "begin": step.begin, "end": step.end,
                 "file": step.file, "line": step.line, "source": step.source, "trouble": step.trouble, "target": step.id == self._stop_before,
                 "status": "warning" if step.problems and step.status == "done" else step.status, "problems": list(step.problems),
                 "next": any(step is one for one in next_ones), "blocked": step.status == "running" and self._waits_for_others(step)}
                for step in list(self.all)]

    def problem(self, id: int | None, text: str) -> None:
        for step in self.all:
            if step.id == id and text not in step.problems:
                step.problems.append(text)

    # ---- the run

    async def do(self, name: str, call, arguments: tuple, more: dict, file: str, line: int):
        """One call of the protocol, as a step. `file` and `line`: where it stands."""
        step = self._arrive(self.describe(name, inspect.signature(call).bind(*arguments, **more).arguments, file, line))
        try:
            await self._gate(step)
            step.status, step.task, step.begin = "running", asyncio.current_task(), self.lab.now()
            inside = STEP.set(step.id)
            try:
                result = await call(*arguments, **more)
            finally:
                STEP.reset(inside)
            step.status = "done"
            return result
        except asyncio.CancelledError:
            step.status = "waiting" if step.begin is None else "stopped"
            raise
        except BaseException as error:
            step.status = "failed"
            self.problem(step.id, str(error) or type(error).__name__)
            raise
        finally:
            step.end = self.lab.now() if step.begin is not None else None

    def describe(self, name: str, arguments: dict, file: str, line: int) -> Planned:
        """What the list says about a call. Each lab has its own words."""
        raise NotImplementedError

    def _arrive(self, real: Planned) -> Step:
        step = self._find(real)
        if step:
            for key, value in vars(real).items():       # the real values. `trouble` goes, too: now we shall see
                setattr(step, key, value)
        else:
            step = Step(**vars(real), id=next(self._ids))
            self.all.insert(self._last, step)
        self._last = max(self._last, self._place(step.id))
        return step

    def _find(self, real: Planned) -> Step | None:
        """The step of the rehearsal that this call is. The first one in the list counts that has not come yet and fits best:

        the same line of the file and the same words; else only the same words; else only the same line.
        Numbers do not count. They are often worked out, for example from the lab time, and are then a little different in every run.
        """
        come = [waiting for waiting, _ in self._at_gate]
        left = [step for step in self.all if step.status == "waiting" and step.name == real.name and not any(step is one for one in come)]
        for fits in (lambda step: (step.words, step.line) == (real.words, real.line), lambda step: step.words == real.words,
                     lambda step: step.line == real.line and step.line):
            if found := next(filter(fits, left), None):
                return found
        return None

    def _place(self, id: int) -> int:
        """Its number in the list, as people count."""
        return next(k for k, step in enumerate(self.all, 1) if step.id == id)

    def _named(self, id: int) -> str:
        return f"Step {self._place(id)} ({self.all[self._place(id) - 1].text})"

    async def _gate(self, step: Step) -> None:
        if step.id == self._stop_before:
            self._stop_before, self._open = None, False
        elif self._stop_before and step.planned and self._place(step.id) > self._place(self._stop_before):
            self.message = (f"{self._named(self._stop_before)} did not come. The protocol went on with step {self._place(step.id)}, "
                            "so the lab stopped here.")
            self._stop_before, self._open = None, False
        if self._open or self._ticket:
            self._ticket = False
        else:
            go = asyncio.Event()
            self._at_gate.append((step, go))
            self._look_until_still()
            try:
                await go.wait()
            finally:
                self._at_gate = [pair for pair in self._at_gate if pair[1] is not go]

    def _let_go(self, count: int) -> None:
        for step, go in self._at_gate[:count]:
            step.status = "running"             # at once: from now on something moves
            go.set()
        del self._at_gate[:count]

    def _something_moves(self) -> bool:
        return any(step.status == "running" and not self._waits_for_others(step) for step in self.all)

    def _waits_for_others(self, step: Step) -> bool:
        """It has begun, but another one is in its way. If that one is held, nothing will change."""
        return step.task is not None and self.lab.locks.is_waiting(step.task)

    def _look_until_still(self) -> None:
        if self._looking is None or self._looking.done():
            self._looking = asyncio.get_running_loop().create_task(self._pause_when_still())

    async def _pause_when_still(self) -> None:
        while not self._open:
            if self.held:
                return await self.lab.clock.pause()
            await asyncio.sleep(LOOK)
