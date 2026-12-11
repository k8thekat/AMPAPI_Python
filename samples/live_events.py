# Copyright (C) 2021-2026 Katelynn Cadwallader. Part of AMPAPI_Python, under the GPL v3 (see LICENSE).
# ruff: noqa: INP001 # the samples are scripts run directly, not a package
"""Print AMP's live events until Ctrl+C: one shard's console, every shard's `ShardStatus.status` and lifecycle, and every task.

It shows the three ways in:
    - a listener, added with the `@shard.listen(...)` decorator or `panel.add_listener(...)`.
    - a stream, an `async for` loop over `panel.stream(...)`.
    - a `wait_for`, `shard.wait_for(...)`, for the first event with a given status or that passes a check.

Start, stop or update a shard from the web panel while it runs to see the events. With the library installed, set the
panel's URL, a login and the ID of the shard whose console to print, then run it:

    AMP_URL=http://192.168.1.10:8443 AMP_USER=admin AMP_PASSWORD=... AMP_SHARD=<shard ID> python samples/live_events.py
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
import os
from typing import Union

from ampapi import ConsoleLine, LifecycleEvent, Panel, RunningTask, Session, Shard, ShardState, ShardStatus


async def main() -> None:
    """Listen until Ctrl+C cancels us, then clean up on the way out."""
    # The hub logs each socket it connects at INFO, which is handy to see in this sample.
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s | %(message)s")
    session = Session(url=os.environ["AMP_URL"], username=os.environ["AMP_USER"], password=os.environ["AMP_PASSWORD"])
    # The last `ShardStatus.status` we printed for each shard, as AMP sends another "state" event when only the shard's heartbeat moved.
    printed: dict[str, Union[ShardState, int]] = {}

    async with Panel(session=session) as panel:
        shard: Shard = await panel.get_shard(shard_id=os.environ["AMP_SHARD"])

        # A listener on a shard hears only that shard. It's called with the shard first, then the event.
        @shard.listen("console")
        async def on_console(shard: Shard, data: ConsoleLine) -> None:
            print(f"[{shard.display_name}] {data.text}")

        # The decorator hands the function back as it was, so we can still name it.
        print(f"Printing {shard.display_name}'s console with {on_console.__name__}.")

        # A listener on the panel hears each shard the logged in user can view, and follows new shards.
        async def on_state(_panel: Panel, data: ShardStatus) -> None:
            if printed.get(data.shard_id) == data.status:
                return

            printed[data.shard_id] = data.status
            status: str = data.status.name if isinstance(data.status, ShardState) else str(data.status)
            print(f"State: {data.shard_id} is now {status}")

        async def on_lifecycle(_panel: Panel, data: LifecycleEvent) -> None:
            if data.message:
                print(f"Lifecycle: {data.shard_id} | {data.message}")

        panel.add_listener(on_state, "state")
        panel.add_listener(on_lifecycle, "lifecycle")

        # A `wait_for` gives the first event that passes its check, here the first `ShardStatus` whose `is_running` is True.
        if shard.state is None or shard.state.is_running is False:
            print(f"Waiting up to 10 minutes for {shard.display_name} to run...")
            with contextlib.suppress(TimeoutError):
                await shard.wait_for("state", check=lambda state: state.is_running, timeout=600)

        # A stream gives the events to a loop. With `history`, the tasks running now come first.
        print("Listening, press Ctrl+C to stop.")
        async with panel.stream("task", history=True) as tasks:
            task: RunningTask
            async for task in tasks:
                # A clone or a move names itself with `name_code` and leaves `name` empty.
                print(f"Task: {task.name or task.name_code} | {task.progress_percent}% | Finished: {task.is_terminal}")


if __name__ == "__main__":
    # The KeyboardInterrupt needs no traceback. Ctrl+C cancels `main`, which logs out on leaving the `async with`.
    with contextlib.suppress(KeyboardInterrupt):
        asyncio.run(main())
