def score_event(event: dict) -> int:
    base = {"info": 10, "low": 25, "medium": 50, "high": 75, "critical": 90}.get(event.get("severity", "info"), 10)
    if event.get("source") in {"falco", "lab"}: base += 5
    if event.get("multi_stage"): base += 6
    return min(100, base)

def classify(score: int) -> str:
    if score >= 90: return "critical"
    if score >= 70: return "high"
    if score >= 45: return "medium"
    if score >= 20: return "low"
    return "info"
