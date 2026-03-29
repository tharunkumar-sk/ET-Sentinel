from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents import SentinelAgent


def test_sentinel_extracts_entities():
    agent = SentinelAgent()
    out = agent.analyze("BREAKING: RBI reviews inflation while RELIANCE announces dividend of ₹500 crore")

    assert out["agent"] == "Sentinel Agent"
    assert "RELIANCE.NS" in out["entities"]["tickers"]
    assert "RBI" in out["entities"]["regulators"]
    assert isinstance(out["processing_time_ms"], int)
