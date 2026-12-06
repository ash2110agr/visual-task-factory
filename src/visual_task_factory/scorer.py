import re


def _norm(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _has_phrase(text: str, phrase: str) -> bool:
    return re.search(rf"\b{re.escape(_norm(phrase))}\b", text) is not None


def score_task(record: dict) -> dict:
    """Adds 'score' (1 or 0) and 'status' to the record."""
    raw = record.get("raw_model_answer")
    if raw is None or not str(raw).strip():
        return {**record, "score": 0, "status": "no_answer"}

    gold = str(record["gold_answer"])
    ans = _norm(str(raw))

    if record["task_type"] == "category_value":
        correct = set(re.findall(r"\d+", ans)) == {gold}
    elif gold == "They are equal":
        correct = any(w in ans for w in ("equal", "same", "tie", "tied"))
    else:
        others = [c for c in record["chart_data"]["categories"] if c != gold]
        correct = _has_phrase(ans, gold) and not any(_has_phrase(ans, c) for c in others)

    return {**record, "score": int(correct), "status": "scored"}


def summarize(records: list) -> dict:
    """Overall accuracy and accuracy per task_type."""
    scored = [r for r in records if r.get("status") == "scored"]
    by_type = {}
    for r in scored:
        t = by_type.setdefault(r["task_type"], {"correct": 0, "total": 0})
        t["total"] += 1
        t["correct"] += r["score"]
    for t in by_type.values():
        t["accuracy"] = round(100 * t["correct"] / t["total"], 1)
    total = len(scored)
    correct = sum(r["score"] for r in scored)
    return {
        "total": total,
        "correct": correct,
        "accuracy": round(100 * correct / total, 1) if total else 0.0,
        "by_task_type": by_type,
    }