"""Copyright (C) 2021-2026 Katelynn Cadwallader.

This file is part of AMPAPI_Python.

AMPAPI_Python is free software; you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation; either version 3, or (at your option)
any later version.

AMPAPI_Python is distributed in the hope that it will be useful, but WITHOUT
ANY WARRANTY; without even the implied warranty of MERCHANTABILITY
or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public
License for more details.

You should have received a copy of the GNU General Public License
along with AMPAPI_Python; see the file COPYING.  If not, write to the Free
Software Foundation, 51 Franklin Street - Fifth Floor, Boston, MA
02110-1301, USA.
"""

from __future__ import annotations

from typing import Any, Optional, TypedDict

# The names below are read at run time by `typing.get_type_hints`, so they can't sit under `TYPE_CHECKING`.
from .common import Principal, WrappedID  # noqa: TC001

__all__: tuple[str, ...] = (
    "RunningSubTaskData",
    "RunningTaskData",
    "TaskResponse",
    "TaskStep",
    "TaskStepProgress",
)


class RunningSubTaskData(TypedDict):
    """The raw form of a :class:`RunningSubTask`, from :attr:`RunningTaskData.subTasks`."""

    name: str
    nameCode: Optional[str]
    progressPercent: int
    isIndeterminate: bool
    message: Optional[str]
    messageCode: Optional[str]
    messageParams: Optional[dict[str, str]]
    state: int
    "A :class:`TaskState` number."
    targetId: Optional[str]


class RunningTaskData(TypedDict):
    """The raw form of a :class:`RunningTask`, from the tasks hub's `TaskUpsert` event and ``GET /api/running-tasks``."""

    id: str
    tenantId: str
    type: str
    name: str
    nameCode: Optional[str]
    nameParams: Optional[dict[str, str]]
    message: Optional[str]
    messageCode: Optional[str]
    messageParams: Optional[dict[str, str]]
    progressPercent: int
    isIndeterminate: bool
    state: int
    "A :class:`TaskState` number."
    isCancellable: bool
    isPrimary: bool
    principal: Principal
    visibility: int
    targetType: str
    targetId: str
    correlationId: WrappedID
    causationActionId: Optional[WrappedID]
    actionId: WrappedID
    origin: int
    rootPrincipal: Principal
    ownerSpireId: str
    runId: str
    subTasks: list[RunningSubTaskData]
    startedAt: str
    completedAt: Optional[str]
    cancellationRequestedAt: Optional[str]
    updatedAt: str
    isTerminal: bool
    staleInSeconds: Optional[int]
    expiresInSeconds: Optional[int]


class TaskResponse(TypedDict):
    """``GET /api/tasks/{tenant_id}/{task_id}``, AMP's own record of a task and its steps.

    The shape differs from a :class:`RunningTask`:

    - It has no `state`, `name`, message or `progressPercent`.
    - It has each step.
    - It stays after the task leaves the running list.
    """

    id: str
    tenantId: str
    ownerSpireId: str
    runId: str
    type: str
    """eg. ``"ApplicationUpdate"``."""
    displayName: str
    """eg. ``"Update my-shard"``."""
    targetType: str
    """eg. ``"Shard"``."""
    targetId: str
    principal: Principal
    visibility: int
    correlationId: WrappedID
    causationActionId: WrappedID
    actionId: WrappedID
    origin: int
    rootPrincipal: Principal
    status: int
    """AMP's numbers, as seen live: 0 not started yet, 1 running, 2 succeeded, 3 failed, 4 cancel asked for (not
    finished)."""
    steps: list[TaskStep]
    currentStep: Optional[TaskStep]
    "The step running now, `None` once finished."
    createdAt: str
    startedAt: Optional[str]
    "`None` until it starts."
    completedAt: Optional[str]
    "`None` until it finishes."
    cancellationRequestedAt: Optional[str]
    """When :meth:`TaskModule.cancel_task` was sent, `None` when it wasn't.
    - Set even when the task finished anyway."""
    isTerminal: bool
    "If the task has finished."


class TaskStep(TypedDict):
    """One step of a task, from :attr:`TaskResponse.steps`, eg. one of an update's download steps."""

    id: str
    index: int
    "From 0."
    handlerType: str
    """What the step does, eg. ``"FetchURL"``, ``"Executable"`` or ``"CreateDirectory"``."""
    displayName: str
    """eg. ``"Server Download"``."""
    status: int
    "AMP's numbers, as seen live: 0 not started, 1 running, 2 succeeded, 3 failed, 4 skipped (after a failed step)."
    # TODO: Type `spanId`, `input`, `output`, `children` and `stackTrace` once a capture shows them filled in (#3-56.4c).
    # Every capture has them `None`, and `children` empty; AMP's OpenAPI gives this reply no shape.
    spanId: Optional[Any]
    input: Optional[Any]
    output: Optional[Any]
    progress: Optional[TaskStepProgress]
    "`None` until the step reports any."
    children: list[Any]
    startedAt: Optional[str]
    completedAt: Optional[str]
    errorMessage: Optional[str]
    """A translation key on a failed step, eg. ``"tasks.error.stepFailed"``."""
    stackTrace: Optional[Any]
    duration: Optional[str]
    """A time span, eg. ``"00:00:00.8139796"``, `None` while the step runs and on a step that never started."""


class TaskStepProgress(TypedDict):
    """How far a step has got, from :attr:`TaskStep.progress`."""

    percent: int
    "How far the whole task has got."
    message: str
    """eg. ``"Server Files Copy"`` or ``"Update complete"``."""
