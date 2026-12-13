from app.detector import Detector
from app.rag import ManualIndex


def reading(pressure):
    return {"temperature": 150.0, "pressure": pressure, "flow": 100.0}


def test_trend_warns_before_limit():
    detector, titles = Detector(), []
    for i in range(60):
        titles += [a["title"] for a in detector.process("R", reading(5.0 + 0.02 * i))]
    assert "Rising Pressure Trend" in titles
    assert "High Pressure" not in titles


def test_limit_breach_is_critical():
    alerts = Detector().process("R", reading(7.0))
    assert alerts[0]["severity"] == "critical"


def test_empty_manual_folder(tmp_path):
    assert ManualIndex(tmp_path).search("pressure") == []