from .scoring import score_event, classify

RULES = {
    "benign_sensitive_file_probe": ("CS003", "Rapid File Activity", "Suspicious sensitive file probe in isolated lab", "T1005", 88),
    "benign_shell_spawn": ("CS002", "Suspicious Child Process", "Unexpected shell process in isolated lab", "T1059", 90),
    "benign_archive_creation": ("CS010", "Multi-Stage Correlation", "Archive staging activity in isolated lab", "T1560", 96),
}

def detect(event: dict) -> dict | None:
    hit = RULES.get(event.get("event_type"))
    if not hit: return None
    score = score_event(event)
    return {"rule_id":hit[0], "rule_name":hit[1], "title": hit[2], "score": score, "severity": classify(score), "mitre": hit[3], "confidence":hit[4], "recommended_response":"Contain and restore the isolated lab baseline."}
