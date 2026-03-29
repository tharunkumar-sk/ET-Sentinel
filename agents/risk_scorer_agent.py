from __future__ import annotations

import time
import sys
from datetime import datetime
from typing import Any, Dict, List

import yfinance as yf
from textblob import TextBlob


def _ensure_utf8_stdout() -> None:
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


class RiskScorerAgent:
    def __init__(self):
        _ensure_utf8_stdout()
        self.risk_thresholds = {"LOW": 30, "MEDIUM": 60, "HIGH": 80, "CRITICAL": 100}
        self.recommendation_map = {
            "LOW": "✅ SAFE TO SHARE — No significant risk detected",
            "MEDIUM": "⚠️ VERIFY BEFORE SHARING — Some concerns found",
            "HIGH": "🔴 DO NOT SHARE — High misinformation risk",
            "CRITICAL": "🚨 CRITICAL — Report to SEBI at sebi.gov.in/sebiweb/",
        }

    def _sentiment_label(self, polarity: float) -> str:
        if polarity <= -0.6:
            return "Very Negative"
        if polarity < -0.1:
            return "Negative"
        if polarity <= 0.1:
            return "Neutral"
        if polarity < 0.7:
            return "Positive"
        return "Very Positive"

    def _fetch_ticker_data(self, ticker: str) -> Dict[str, Any]:
        try:
            tk = yf.Ticker(ticker)
            info = tk.info or {}
            hist = tk.history(period="2d")

            if hist is None or hist.empty or "Close" not in hist:
                raise ValueError("No market history available")

            closes = hist["Close"].dropna().tolist()
            if not closes:
                raise ValueError("No close prices available")

            price = float(closes[-1])
            previous_close = float(closes[-2]) if len(closes) > 1 else float(info.get("previousClose") or price)
            change_percent = ((price - previous_close) / previous_close * 100) if previous_close else 0.0

            return {
                "price": price,
                "previous_close": previous_close,
                "change_percent": change_percent,
                "volume": int(info.get("volume") or 0),
                "market_cap": int(info.get("marketCap") or 0),
            }
        except Exception:
            return {
                "price": None,
                "previous_close": None,
                "change_percent": 0.0,
                "volume": 0,
                "market_cap": 0,
            }

    def _risk_level(self, score: int) -> str:
        if score <= 30:
            return "LOW"
        if score <= 60:
            return "MEDIUM"
        if score <= 80:
            return "HIGH"
        return "CRITICAL"

    def _risk_color_emoji(self, level: str) -> Dict[str, str]:
        mapping = {
            "LOW": {"color": "green", "emoji": "🟢"},
            "MEDIUM": {"color": "orange", "emoji": "🟡"},
            "HIGH": {"color": "red", "emoji": "🔴"},
            "CRITICAL": {"color": "darkred", "emoji": "🚨"},
        }
        return mapping.get(level, {"color": "orange", "emoji": "🟡"})

    def _investor_actions(self, level: str) -> List[str]:
        if level == "LOW":
            return [
                "Proceed with normal caution",
                "Cross-check with ET Markets",
                "Monitor position as usual",
            ]
        if level == "MEDIUM":
            return [
                "Verify on NSE/BSE official website before trading",
                "Check ET Markets for official coverage",
                "Wait 30 minutes for institutional confirmation",
            ]
        if level == "HIGH":
            return [
                "Do NOT make any trade based on this news",
                "Check sebi.gov.in for official announcements",
                "Alert your broker and fellow investors",
            ]
        return [
            "STOP — Do not trade under any circumstances",
            "Report this to SEBI: sebi.gov.in/sebiweb/",
            "Forward this alert to your investor group immediately",
        ]

    def score(self, sentinel_output: Dict[str, Any], verifier_output: Dict[str, Any]) -> Dict[str, Any]:
        start_time = time.time()
        log: List[str] = []

        print("📊 Risk Scorer: Analyzing sentiment...")
        headline = str(sentinel_output.get("headline", ""))
        blob = TextBlob(headline)
        polarity = float(blob.sentiment.polarity)
        subjectivity = float(blob.sentiment.subjectivity)
        sentiment_label = self._sentiment_label(polarity)
        print(f"📊 Risk Scorer: Sentiment polarity: {polarity:.3f} ({sentiment_label})")

        tickers = sentinel_output.get("entities", {}).get("tickers", []) or []
        if not tickers:
            tickers = ["^NSEI"]

        print(f"📊 Risk Scorer: Fetching market data for {tickers}...")
        market_data: Dict[str, Dict[str, Any]] = {}
        for ticker in tickers:
            market_data[ticker] = self._fetch_ticker_data(ticker)

        verified = bool(verifier_output.get("verified", False))
        base = 20 if verified else 70
        risk_score = base

        red_flag_count = int(verifier_output.get("red_flag_count", 0))
        red_flags = verifier_output.get("red_flags", []) or []
        confidence = float(verifier_output.get("confidence_score", 0.0))
        source_credibility = str(verifier_output.get("source_credibility", "UNKNOWN")).upper()

        if red_flag_count >= 3:
            risk_score += 15
        elif red_flag_count in (1, 2):
            risk_score += 8

        if polarity < -0.5:
            risk_score += 15
        if polarity > 0.7:
            risk_score += 10
        if subjectivity > 0.7:
            risk_score += 8
        if source_credibility == "UNKNOWN":
            risk_score += 12
        elif source_credibility == "LOW":
            risk_score += 8

        if any((flag.get("severity") == "CRITICAL") for flag in red_flags):
            risk_score += 20

        if confidence < 0.2:
            risk_score += 15
        if confidence > 0.8 and verified:
            risk_score -= 15

        risk_score = max(0, min(100, risk_score))
        level = self._risk_level(risk_score)
        visual = self._risk_color_emoji(level)
        recommendation = self.recommendation_map[level]
        actions = self._investor_actions(level)

        primary_ticker = tickers[0] if tickers else "^NSEI"
        primary_market = market_data.get(primary_ticker, {})
        market_cap = primary_market.get("market_cap") or 0

        if tickers and market_cap:
            lower = market_cap * 0.01 / 10_000_000
            upper = market_cap * 0.05 / 10_000_000
            market_impact_estimate = (
                f"If viral, estimated ₹{lower:,.2f}Cr - ₹{upper:,.2f}Cr impact on {primary_ticker}"
            )
        else:
            market_impact_estimate = (
                "Estimated market impact: ₹500Cr - ₹2,000Cr if this reaches 1L+ investors"
            )

        log.append(f"Base score {base} adjusted to {risk_score}")
        log.append(f"Sentiment={polarity:.3f}, subjectivity={subjectivity:.3f}")
        log.append(f"Source credibility={source_credibility}, confidence={confidence:.2f}")

        processing_time_ms = int((time.time() - start_time) * 1000)
        print(f"📊 Risk Scorer: Base score: {base} | Final score: {risk_score} | Level: {level}")

        return {
            "agent": "Risk Scorer",
            "risk_score": int(risk_score),
            "risk_level": level,
            "risk_color": visual["color"],
            "risk_emoji": visual["emoji"],
            "sentiment_polarity": float(round(polarity, 3)),
            "sentiment_label": sentiment_label,
            "subjectivity": float(round(subjectivity, 3)),
            "market_data": market_data,
            "primary_ticker": primary_ticker,
            "market_impact_estimate": market_impact_estimate,
            "recommendation": recommendation,
            "investor_actions": actions,
            "processing_time_ms": processing_time_ms,
            "log": log,
        }
