"""Fleet replay. There is deliberately no label argument in the scheduler."""
import numpy as np

BPS = (10, 100, 500, 1000)
H = 10
LEADS = (1, 3, 5, 10)


def quota(count, prior, bps):
    return ((prior+count)*bps)//10000 - (prior*bps)//10000


def marginal(prob, age):
    """Probability of the portion of the next H steps not covered by the last alert."""
    covered = np.maximum(0, H-age)
    # If the most recent review was at s, then u in [t+1,s+H] is a duplicate.
    return (prob*(np.arange(1, H+1)[None, :] > covered[:, None])).sum(1)


def rounds(fold, time):
    # Ordering of folds is fixed in advance. No dependence on future event times.
    for f in np.unique(fold):
        for t in np.unique(time[fold == f]):
            yield np.flatnonzero((fold == f) & (time == t))


def schedule(ids, time, batches, bps, scores, ties):
    """One action per active episode per batch. Only present and past rows affect a decision."""
    last = {key: np.full(ids.max()+1, -H, dtype=int) for key in scores if key.startswith(("net_", "pause_", "once_"))}
    chosen = {key: np.zeros(len(time), bool) for key in scores}
    chances = np.zeros(len(time))
    total = 0
    for ix in batches:
        k = quota(len(ix), total, bps)
        total += len(ix)
        if k == 0:
            continue
        chances[ix] = k/len(ix)
        for key, pred in scores.items():
            val = pred[ix]
            if key.startswith("net_"):
                val = marginal(val, time[ix]-last[key][ids[ix]])
            elif key.startswith(("pause_", "once_")):
                elapsed = time[ix]-last[key][ids[ix]]
                avoid = elapsed <= H if key.startswith("pause_") else last[key][ids[ix]] > 0
                val = val.sum(axis=1)-2.0*avoid
            elif val.ndim == 2:
                val = val.sum(axis=1)
            use = ix[np.lexsort((ties[ix], -val))[:k]]
            if key in last:
                last[key][ids[use]] = time[use]
            chosen[key][use] = True
    assert all(mask.sum() == total*bps//10000 for mask in chosen.values())
    return chosen, chances


def oracle(ids, event, time, batches, bps, lo=1, hi=H):
    """Earliest-deadline matching for fixed batch slots, using labels for diagnosis only."""
    used = np.zeros(ids.max()+1, bool)
    n = 0
    for ix in batches:
        k = quota(len(ix), n, bps)
        n += len(ix)
        if not k:
            continue
        gap = event[ix]-time[ix]
        eligible = ix[(gap >= lo) & (gap <= hi) & ~used[ids[ix]]]
        used[ids[eligible[np.argsort(event[eligible])[:k]]]] = True
    return used


def outcome(ids, time, event, mask, lo=1, hi=H, random=False):
    valid = (event-time >= lo) & (event-time <= hi)
    count = ids.max()+1
    if random:
        miss = np.ones(count)
        np.multiply.at(miss, ids[valid], 1.-mask[valid])
        return 1.-miss
    return (np.bincount(ids[valid & mask], minlength=count) > 0).astype(float)
