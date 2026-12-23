"""Compare two shares when runs of the same week can fail together, and adjust for many comparisons.

The method is in docs/analysis/rerun-study-protocol.md. Every function also takes many invented studies at once, in
the first dimension of the arrays, so check_comparisons.py can test the same code that calculates the results.
"""

import numpy as np

Z = 1.959963984540054


def p_value(t, freedom):
    """The two-sided p-value of Student's t. With t = sqrt(freedom) * tan(angle), the area has no infinite tail."""
    angle = np.linspace(0, np.pi / 2, 20_001)
    height = np.cos(angle) ** (freedom - 1)
    area = np.concatenate([[0], np.cumsum((height[1:] + height[:-1]) / 2)])
    return np.interp(np.arctan(np.abs(t) / np.sqrt(freedom)), angle, 1 - area / area[-1])


def holm(p):
    """Adjust the p-values of one family (Holm). The last dimension holds the comparisons."""
    p = np.asarray(p, dtype=float)
    order = np.argsort(p, axis=-1)
    count = p.shape[-1]
    raised = np.take_along_axis(p, order, -1) * (count - np.arange(count))
    adjusted = np.empty_like(p)
    np.put_along_axis(adjusted, order, np.minimum(np.maximum.accumulate(raised, axis=-1), 1), -1)
    return adjusted


def effective_weeks(runs):
    """How many weeks of equal size carry the same information. One large week cannot count as several."""
    runs = np.asarray(runs, dtype=float)
    return runs.sum() ** 2 / (runs ** 2).sum()


def _parts(successes, runs):
    """The share, how much each week moves it away from the average, and its variance if all runs were independent."""
    total = runs.sum()
    share = successes.sum(-1) / total
    moves = (successes - share[..., None] * runs) / total
    return share, moves, share * (1 - share) / total


def compare(successes_a, runs_a, successes_b, runs_b):
    """Compare two shares over the same list of weeks, with 0 runs where a group has none.

    Returns the difference, its standard error, and the p-value. The error comes from how much each week moves the
    difference, and it is never smaller than for independent runs.
    """
    runs_a, runs_b = np.asarray(runs_a, dtype=float), np.asarray(runs_b, dtype=float)
    share_a, moves_a, alone_a = _parts(np.asarray(successes_a, dtype=float), runs_a)
    share_b, moves_b, alone_b = _parts(np.asarray(successes_b, dtype=float), runs_b)
    weeks = min(effective_weeks(runs_a), effective_weeks(runs_b))
    by_week = weeks / (weeks - 1) * ((moves_a - moves_b) ** 2).sum(-1)
    error = np.sqrt(np.maximum(np.maximum(by_week, alone_a + alone_b), 1e-12))
    return share_a - share_b, error, p_value((share_a - share_b) / error, weeks - 1)


def compare_with(successes, runs, value):
    """Compare one share with a fixed value, such as 50%."""
    runs = np.asarray(runs, dtype=float)
    share, moves, alone = _parts(np.asarray(successes, dtype=float), runs)
    weeks = effective_weeks(runs)
    error = np.sqrt(np.maximum(np.maximum(weeks / (weeks - 1) * (moves ** 2).sum(-1), alone), 1e-12))
    return share - value, error, p_value((share - value) / error, weeks - 1)


def compare_months(successes, runs, month, pairs):
    """Compare pairs of months of one project. A month has only four or five weeks, too few to show how much they vary.

    So the spread of the weeks around their own month comes from all the months of the project together.
    """
    successes, runs, month = np.asarray(successes, dtype=float), np.asarray(runs, dtype=float), np.asarray(month)
    months = month.max() + 1
    total = np.bincount(month, runs, months)
    green = np.stack([successes[..., month == m].sum(-1) for m in range(months)], -1)
    share = green / total
    expected = share[..., month]
    variance = np.maximum(expected * (1 - expected), 1e-3) * runs
    freedom = len(runs) - months
    spread = np.maximum(((successes - expected * runs) ** 2 / variance).sum(-1) / freedom, 1)
    results = []
    for a, b in pairs:
        both = (green[..., a] + green[..., b]) / (total[a] + total[b])
        error = np.sqrt(np.maximum(both * (1 - both), 1e-3) * (1 / total[a] + 1 / total[b]) * spread)
        change = share[..., b] - share[..., a]
        results.append((change, error, p_value(change / error, freedom)))
    return results


def times_fewer_runs(successes, runs):
    """How many times fewer independent runs would be as certain as these runs, at least 1."""
    runs = np.asarray(runs, dtype=float)
    share, moves, alone = _parts(np.asarray(successes, dtype=float), runs)
    weeks = len(runs)
    return np.maximum(weeks / (weeks - 1) * (moves ** 2).sum(-1) / np.maximum(alone, 1e-12), 1)


def interval(successes, runs, fewer=1):
    """The 95% Wilson interval of a share, as wide as for `fewer` times fewer runs."""
    share, count = successes / runs, runs / fewer
    center = (share + Z ** 2 / (2 * count)) / (1 + Z ** 2 / count)
    margin = Z * np.sqrt(share * (1 - share) / count + Z ** 2 / (4 * count ** 2)) / (1 + Z ** 2 / count)
    return center - margin, center + margin
