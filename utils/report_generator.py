from __future__ import annotations

import json
from datetime import datetime
from typing import Dict, Any


class ReportGenerator:
    def generate_text_report(self, all_outputs: Dict[str, Any]) -> str:
        sentinel = all_outputs.get("sentinel", {})
        verifier = all_outputs.get("verifier", {})
        risk = all_outputs.get("risk", {})
        dispatcher = all_outputs.get("dispatcher", {})

        return dispatcher.get(
            "alert_text",
            (
                "ET Sentinel Report\n"
                f"Headline: {sentinel.get('headline', '')}\n"
                f"Risk: {risk.get('risk_level', 'UNKNOWN')} ({risk.get('risk_score', 0)}/100)\n"
                f"Verified: {verifier.get('verified', False)}\n"
                f"Recommendation: {risk.get('recommendation', '')}\n"
            ),
        )

    def generate_audit_trail(self, all_outputs: Dict[str, Any]) -> str:
        sentinel = all_outputs.get("sentinel", {})
        verifier = all_outputs.get("verifier", {})
        risk = all_outputs.get("risk", {})
        dispatcher = all_outputs.get("dispatcher", {})

        audit = {
            "generated_at": datetime.now().isoformat(),
            "analysis_id": dispatcher.get("alert_id", "N/A"),
            "decision_points": {
                "source_trusted": sentinel.get("source_trusted"),
                "red_flag_count": verifier.get("red_flag_count"),
                "confidence_score": verifier.get("confidence_score"),
                "risk_score": risk.get("risk_score"),
                "risk_level": risk.get("risk_level"),
            },
            "processing_times_ms": {
                "sentinel": sentinel.get("processing_time_ms"),
                "verifier": verifier.get("processing_time_ms"),
                "risk_scorer": risk.get("processing_time_ms"),
                "dispatcher": dispatcher.get("processing_time_ms"),
            },
            "outputs": {
                "sentinel": sentinel,
                "verifier": verifier,
                "risk": risk,
                "dispatcher": dispatcher,
            },
        }
        return json.dumps(audit, indent=2, default=str)

    def format_for_display(self, all_outputs: Dict[str, Any]) -> Dict[str, Any]:
        sentinel = all_outputs.get("sentinel", {})
        verifier = all_outputs.get("verifier", {})
        risk = all_outputs.get("risk", {})
        dispatcher = all_outputs.get("dispatcher", {})

        return {
            "headline": sentinel.get("headline", ""),
            "cleaned_headline": sentinel.get("cleaned_headline", ""),
            "source": sentinel.get("source_domain", "unknown"),
            "tickers": sentinel.get("entities", {}).get("tickers", []),
            "regulators": sentinel.get("entities", {}).get("regulators", []),
            "verified": verifier.get("verified", False),
            "confidence": verifier.get("confidence_score", 0.0),
            "red_flags": verifier.get("red_flags", []),
            "risk_score": risk.get("risk_score", 0),
            "risk_level": risk.get("risk_level", "UNKNOWN"),
            "recommendation": risk.get("recommendation", ""),
            "investor_actions": risk.get("investor_actions", []),
            "alert_id": dispatcher.get("alert_id", ""),
            "notification_channels": dispatcher.get("notification_channels", []),
        }
