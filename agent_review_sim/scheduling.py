"""Scheduling rules shared by the study and the coordinator."""

from .scenario import Window


def dispatch_order(ready, rank, not_before, use_plan, now):
    return sorted(
        (stage for stage in ready if not_before.get(stage, 0) <= now),
        key=lambda stage: (0 if use_plan else ready[stage], rank[stage]),
    )


def window_at(windows: tuple[Window, ...], now: int) -> Window | None:
    return next((window for window in windows if window.start <= now < window.end), None)


def review_fits(window: Window | None, now: int, duration: int) -> bool:
    return window is not None and now + duration <= window.end
