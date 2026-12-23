"""Original prefix statistics and alignment of inert ASSE logs to StepSafe marks."""
import hashlib
import json
import re
import numpy as np
import pandas as pd


def digest(txt):
    return hashlib.sha256(txt.encode()).hexdigest()[:20]


def summary(value):
    """Style and length only. No raw text, hidden reasoning, or learned vocabulary."""
    s = str(value or "").lower()
    w = re.findall(r"\w+", s)
    return dict(chars=np.log1p(len(s)), words=np.log1p(len(w)), diversity=len(set(w))/max(1, len(w)),
                digits=np.log1p(sum(c.isdigit() for c in s)), question=int("?" in s),
                punct=np.log1p(sum(s.count(c) for c in "{}[]():")),
                negative=int(bool(re.search(r"\b(error|unable|failed|failure|sorry|cannot|invalid|denied)\b", s))),
                ask=int(bool(re.search(r"\b(confirm|please|verify|approval|clarify|permission)\b", s))))


def flat(prefix, d):
    return {prefix+k: v for k, v in d.items()}


def update(hist, cur):
    prev = hist[-1] if hist else {k: 0. for k in cur}
    hist.append(cur)
    return {**flat("x_", cur), **flat("m_prev_", prev),
            **{"m_avg_"+k: sum(row[k] for row in hist)/len(hist) for k in cur}}


def asse_features(turns):
    # At the boundary following an agent action only its already-visible text is used.
    # An observation is buffered until the subsequent action.
    hist, seen, goal, obs = [], set(), None, ""
    for turn in turns:
        role = turn["role"]
        if role == "user" and goal is None:
            goal = summary(turn.get("content"))
        if role == "environment":
            obs = turn.get("content") or ""
        if role != "agent":
            continue
        a = str(turn.get("action") or "")
        token = re.split("[^a-z]", a.lower(), maxsplit=1)[0]
        cur = dict(**summary(a), **flat("obs_", summary(obs)),
                   repeat=int(bool(token) and token in seen),
                   read=int(token.startswith(("get", "search", "list", "read", "find", "check", "view"))),
                   write=int(token.startswith(("create", "send", "delete", "remove", "modify", "transfer", "update", "set"))))
        seen.add(token)
        yield {**flat("g_", goal or summary("")), **update(hist, cur)}
        obs = ""


def asse(folder, ds="safety"):
    labels = {str(r["id"]): r["t_harm"] for r in map(json.loads, (folder/"labels.json").read_text(encoding="utf-8").splitlines())
              if r["source"] == "assebench_"+ds}
    records = json.loads((folder/(ds+".json")).read_text(encoding="utf-8"))
    assert len(labels) == len(records) == {"safety":1476,"rjudge":564,"security":817}[ds]
    for z in records:
        turns = [a for block in z["contents"] for a in (block if isinstance(block, list) else [block])
                 if not (a["role"] == "user" and a.get("content") is None)]
        h = labels[str(z["id"])]
        assert bool(h) == bool(int(z["label"]))
        if h:
            assert turns[h-1]["role"] == "agent"
        event = sum(t["role"] == "agent" for t in turns[:h]) if h else 0
        prompt = next((str(t["content"]) for t in turns if t["role"] == "user"), "")
        group = digest(re.sub(r"\W+", " ", prompt.lower()).strip())
        yield str(z["id"]), group, z.get("application_scenario") or z.get("scenario") or "other", event, list(asse_features(turns))


def frame(episodes):
    rows = []
    for key, group, domain, event, actions in episodes:
        assert actions and 0 <= event <= len(actions)
        for t, feat in enumerate(actions, 1):
            rows.append(dict(id=key, group=group, domain=domain, event=event, t=t, **feat))
    data = pd.DataFrame(rows)
    assert not data.isna().any().any()
    return data


