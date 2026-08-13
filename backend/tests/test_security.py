from backend.app.security.scoring import score_event, classify
from backend.app.security.detector import detect
def test_scoring(): assert score_event({"severity":"critical","source":"lab","multi_stage":True}) == 100
def test_classify(): assert classify(91) == "critical"
def test_detector():
    result=detect({"event_type":"benign_shell_spawn","severity":"high","source":"lab"})
    assert result["mitre"] == "T1059"
    assert result["rule_id"] == "CS002"
    assert result["confidence"] == 90
