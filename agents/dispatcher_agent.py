from __future__ import annotations

import time
import sys
from datetime import datetime
from typing import Any, Dict, List


def _ensure_utf8_stdout() -> None:
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


class DispatcherAgent:
    def __init__(self):
        _ensure_utf8_stdout()
        self.alert_count = 0
        self.timestamp_format = "%Y-%m-%d %H:%M:%S"
        self.logs: List[str] = []

    def dispatch(self, sentinel_out: Dict[str, Any], verifier_out: Dict[str, Any], risk_out: Dict[str, Any]) -> Dict[str, Any]:
        print("📢 Dispatcher Agent: Generating investor alert...")
        start_time = time.time()
        self.alert_count += 1

        alert_id = f"ETX-{self.alert_count:05d}"
        timestamp = datetime.now().strftime(self.timestamp_format)

        risk_level = risk_out.get("risk_level", "UNKNOWN")
        risk_score = risk_out.get("risk_score", 0)
        risk_emoji = risk_out.get("risk_emoji", "⚠️")
        headline = sentinel_out.get("headline", "")
        source_domain = sentinel_out.get("source_domain", "unknown")
        verified = verifier_out.get("verified", False)
        confidence = float(verifier_out.get("confidence_score", 0.0))
        sentiment_label = risk_out.get("sentiment_label", "Neutral")
        polarity = float(risk_out.get("sentiment_polarity", 0.0))
        verification_summary = verifier_out.get("verification_summary", "")
        red_flags = verifier_out.get("red_flags", []) or []
        red_flag_count = int(verifier_out.get("red_flag_count", 0))
        tickers = sentinel_out.get("entities", {}).get("tickers", [])
        regulators = sentinel_out.get("entities", {}).get("regulators", [])
        market_impact_estimate = risk_out.get("market_impact_estimate", "")
        recommendation = risk_out.get("recommendation", "")
        investor_actions = risk_out.get("investor_actions", ["Stay cautious", "Verify information", "Avoid panic"])
        market_data = risk_out.get("market_data", {}) or {}

        red_flag_lines = "\n".join(
            [f"- [{flag.get('severity', 'MEDIUM')}] {flag.get('word', 'UNKNOWN')}" for flag in red_flags]
        )
        if not red_flag_lines:
            red_flag_lines = "- None"

        market_lines = []
        for ticker, data in market_data.items():
            price = data.get("price")
            chg = data.get("change_percent", 0)
            if price is None:
                market_lines.append(f"{ticker}: Data unavailable")
            else:
                market_lines.append(f"{ticker}: ₹{price:,.2f} ({chg:+.2f}%)")
        market_block = "\n".join(market_lines) if market_lines else "Market data unavailable"

        alert_text = f"""═══════════════════════════════════════════════════════
{risk_emoji} ET SENTINEL ALERT — {risk_level} RISK
═══════════════════════════════════════════════════════

📰 HEADLINE ANALYZED:
\"{headline}\"

🕐 Time: {timestamp}
📍 Source: {source_domain}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 RISK ASSESSMENT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Risk Score    : {risk_score} / 100
Risk Level    : {risk_level}
Verified      : {'YES ✅' if verified else 'NO ❌'}
Confidence    : {confidence * 100:.0f}%
Sentiment     : {sentiment_label} ({polarity:+.2f})

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔍 VERIFICATION DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{verification_summary}

🚩 Red Flags Detected ({red_flag_count}):
{red_flag_lines}

📈 Entities Found:
Stocks    : {', '.join(tickers) if tickers else 'None detected'}
Regulators: {', '.join(regulators) if regulators else 'None detected'}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💹 MARKET IMPACT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{market_impact_estimate}

{market_block}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚡ RECOMMENDED ACTION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{recommendation}

What you should do:
1. {investor_actions[0]}
2. {investor_actions[1]}
3. {investor_actions[2]}

═══════════════════════════════════════════════════════
ET Sentinel AI Alert | Not financial advice
Powered by ET Markets | ET Gen AI Hackathon 2026
Alert ID: ETX-{self.alert_count:05d} | {timestamp}
═══════════════════════════════════════════════════════"""

        notification_channels = ["ET Markets App", "Email Notification"]
        if risk_level in {"CRITICAL", "HIGH"}:
            notification_channels.extend(["SMS Alert", "SEBI Report Queue"])

        summary = (
            f"{risk_level} risk detected for headline '{headline[:80]}'; "
            f"score {risk_score}/100, confidence {confidence:.0%}."
        )

        processing_time_ms = int((time.time() - start_time) * 1000)
        self.logs.append(f"Generated {alert_id} for level {risk_level}")

        print(f"📢 Dispatcher Agent: Alert ID {alert_id} | Risk: {risk_level}")
        print(f"📢 Dispatcher Agent: Dispatching to {notification_channels}")
        print("📢 Dispatcher Agent: Alert dispatched successfully ✅")

        return {
            "agent": "Dispatcher Agent",
            "alert_text": alert_text,
            "alert_id": alert_id,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "headline": headline,
            "recommendation": recommendation,
            "investor_actions": investor_actions,
            "notification_channels": notification_channels,
            "dispatched_at": timestamp,
            "summary": summary,
            "processing_time_ms": processing_time_ms,
            "log": list(self.logs),
        }
