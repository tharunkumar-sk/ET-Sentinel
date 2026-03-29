from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents import SentinelAgent, VerifierAgent, RiskScorerAgent, DispatcherAgent


def run_fake_headline_test() -> bool:
    fake_headline = "BREAKING: Reliance promoters announce GUARANTEED RETURNS and INSIDER TIP for 100% PROFIT"

    sentinel = SentinelAgent()
    verifier = VerifierAgent()
    scorer = RiskScorerAgent()
    dispatcher = DispatcherAgent()

    s_out = sentinel.analyze(fake_headline)
    v_out = verifier.verify(s_out)
    r_out = scorer.score(s_out, v_out)
    d_out = dispatcher.dispatch(s_out, v_out, r_out)

    passed = r_out["risk_score"] > 60
    print(f"[{'PASS' if passed else 'FAIL'}] Fake headline risk test | score={r_out['risk_score']} | alert={d_out['alert_id']}")
    return passed


def run_real_headline_test() -> bool:
    real_headline = "RBI keeps repo rate unchanged in scheduled monetary policy review"

    sentinel = SentinelAgent()
    verifier = VerifierAgent()
    scorer = RiskScorerAgent()
    dispatcher = DispatcherAgent()

    s_out = sentinel.analyze(real_headline, "https://rbi.org.in")
    v_out = verifier.verify(s_out)
    r_out = scorer.score(s_out, v_out)
    d_out = dispatcher.dispatch(s_out, v_out, r_out)

    passed = v_out["verified"] is True
    print(
        f"[{'PASS' if passed else 'FAIL'}] Real headline verification test | "
        f"verified={v_out['verified']} | confidence={v_out['confidence_score']:.2f} | alert={d_out['alert_id']}"
    )
    return passed


def main() -> None:
    print("Running ET Sentinel end-to-end tests...")
    fake_ok = run_fake_headline_test()
    real_ok = run_real_headline_test()

    if fake_ok and real_ok:
        print("Overall Result: PASS")
    else:
        print("Overall Result: FAIL")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
