from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents import SentinelAgent, VerifierAgent


def test_verifier_returns_confidence_range():
    sentinel = SentinelAgent()
    verifier = VerifierAgent()

    sent_out = sentinel.analyze("RBI keeps repo rate unchanged in scheduled monetary policy review")
    ver_out = verifier.verify(sent_out)

    assert ver_out["agent"] == "Verifier Agent"
    assert 0.0 <= ver_out["confidence_score"] <= 1.0
    assert isinstance(ver_out["red_flags"], list)
