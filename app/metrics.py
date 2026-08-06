"""Aggregation math for report values.

These helpers turn a list of per-order numbers into a single summary figure.
They are deliberately strict about types and empty inputs so a report never
raises on a tenant that has no matching orders yet.
"""

from typing import List


def _numeric(values: List) -> List[float]:
    cleaned = []
    for value in values:
        if isinstance(value, bool):
            cleaned.append(1.0 if value else 0.0)
        elif isinstance(value, (int, float)):
            cleaned.append(float(value))
    return cleaned


def total(values: List) -> float:
    return sum(_numeric(values))


def average(values: List) -> float:
    nums = _numeric(values)
    if not nums:
        return 0.0
    return sum(nums) / len(nums)


def percentile(values: List, pct: float) -> float:
    nums = sorted(_numeric(values))
    if not nums:
        return 0.0
    if pct <= 0:
        return nums[0]
    if pct >= 100:
        return nums[-1]
    rank = (pct / 100.0) * (len(nums) - 1)
    low = int(rank)
    high = min(low + 1, len(nums) - 1)
    fraction = rank - low
    return nums[low] + (nums[high] - nums[low]) * fraction


def count_truthy(values: List) -> int:
    return sum(1 for value in values if value)


AGGREGATES = {
    "sum": total,
    "avg": average,
    "count": count_truthy,
    "p50": lambda values: percentile(values, 50),
    "p90": lambda values: percentile(values, 90),
    "p95": lambda values: percentile(values, 95),
}


def summarize(values: List, aggregate: str) -> float:
    func = AGGREGATES.get(aggregate, average)
    return func(values)
