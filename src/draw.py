"""Core Secret Santa draw and dropout logic (zero AWS dependencies)."""

from __future__ import annotations

import random
from typing import Iterable, Mapping


def normalize_blocked_pairs(
    blocked_pairs: Iterable[tuple[str, str] | list[str] | Mapping[str, str]] | None,
) -> set[tuple[str, str]]:
    """Normalize blocked pairs into a set of (giver, receiver) tuples."""
    blocked: set[tuple[str, str]] = set()
    if not blocked_pairs:
        return blocked

    for entry in blocked_pairs:
        if isinstance(entry, (list, tuple)) and len(entry) >= 2:
            giver, receiver = entry[0], entry[1]
        elif isinstance(entry, Mapping):
            giver = entry.get("giver")
            receiver = entry.get("receiver")
        else:
            raise ValueError(
                "Each blocked pair must be [giver, receiver] or {'giver': ..., 'receiver': ...}."
            )

        if not isinstance(giver, str) or not isinstance(receiver, str):
            raise ValueError("Blocked pair names must be strings.")

        blocked.add((giver.strip(), receiver.strip()))
    return blocked


def _has_blocked_pair(order: list[str], blocked: set[tuple[str, str]]) -> bool:
    """Return True if any consecutive pair in the circular order is blocked."""
    count = len(order)
    for idx, giver in enumerate(order):
        receiver = order[(idx + 1) % count]
        if (giver, receiver) in blocked:
            return True
    return False


def draw_circle(
    participants: list[str],
    blocked_pairs: Iterable[tuple[str, str] | list[str] | Mapping[str, str]] | None = None,
    *,
    max_attempts: int = 1000,
    rng: random.Random | None = None,
) -> dict[str, object]:
    """Shuffle participants into a single circular Secret Santa chain.

    Each person gifts the next person in the circle, reshuffling if any
    blocked pair appears.
    """
    if not isinstance(participants, list):
        raise ValueError("participants must be a list of names.")

    cleaned = [p.strip() if isinstance(p, str) else "" for p in participants]
    if any(not p for p in cleaned):
        raise ValueError("All participants must be non-empty strings.")
    if len(set(cleaned)) != len(cleaned):
        raise ValueError("Participants must be unique.")
    if len(cleaned) < 2:
        raise ValueError("At least 2 participants are required for a Secret Santa draw.")

    blocked = normalize_blocked_pairs(blocked_pairs)
    shuffler = rng or random

    for _ in range(max_attempts):
        order = list(cleaned)
        shuffler.shuffle(order)
        if not _has_blocked_pair(order, blocked):
            assignments = {
                order[i]: order[(i + 1) % len(order)] for i in range(len(order))
            }
            return {"assignments": assignments, "cycle": order}

    raise ValueError(
        f"Could not find a valid Secret Santa circle after {max_attempts} attempts due to blocked pairs."
    )


def handle_dropout(
    assignments: Mapping[str, str],
    dropout: str,
    blocked_pairs: Iterable[tuple[str, str] | list[str] | Mapping[str, str]] | None = None,
) -> dict[str, object]:
    """Reassign a dropout's Santa to the dropout's recipient.

    Only one person's assignment changes, and the newly formed pair is
    checked against blocked_pairs.
    """
    if not isinstance(assignments, Mapping):
        raise ValueError("assignments must be a mapping of giver -> receiver.")
    if len(assignments) < 3:
        raise ValueError(
            "At least 3 participants are required before a dropout can be reassigned."
        )

    target_name = dropout.strip() if isinstance(dropout, str) else ""
    if not target_name or target_name not in assignments:
        raise ValueError(f'Dropout "{dropout}" was not found in assignments.')

    santa = next(
        (giver for giver, receiver in assignments.items() if receiver == target_name),
        None,
    )
    if santa is None:
        raise ValueError(f'Could not find a Santa assigned to "{target_name}".')

    new_target = assignments[target_name]
    if santa == new_target:
        raise ValueError("Reassignment would make a participant gift themselves.")

    blocked = normalize_blocked_pairs(blocked_pairs)
    if (santa, new_target) in blocked:
        raise ValueError(f"Cannot reassign {santa} -> {new_target}: pair is blocked.")

    next_assignments = dict(assignments)
    del next_assignments[target_name]
    next_assignments[santa] = new_target

    return {
        "assignments": next_assignments,
        "updated": {
            "santa": santa,
            "previousTarget": target_name,
            "newTarget": new_target,
        },
    }
