"""PT-M30c: one writer at a time per save. A second turn or action on the same save waits for
the first (it read the whole state in a transaction of its own and met "database is locked"
when the two overlapped); another save is not held up."""

from __future__ import annotations

import threading
import time
from pathlib import Path

from ptk.db.saves import writing


def test_a_second_writer_on_the_same_save_waits(tmp_path: Path) -> None:
    save = tmp_path / "a.ptk.sqlite"
    events: list[str] = []
    entered = threading.Event()

    def first() -> None:
        with writing(save):
            events.append("first in")
            entered.set()
            time.sleep(0.2)
            events.append("first out")

    def second() -> None:
        entered.wait()
        with writing(save):
            events.append("second in")

    threads = [threading.Thread(target=first), threading.Thread(target=second)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=5)
    assert events == ["first in", "first out", "second in"]


def test_another_save_is_not_held_up(tmp_path: Path) -> None:
    with writing(tmp_path / "a.ptk.sqlite"):
        done = threading.Event()

        def other() -> None:
            with writing(tmp_path / "b.ptk.sqlite"):
                done.set()

        t = threading.Thread(target=other)
        t.start()
        assert done.wait(timeout=2)
        t.join()
