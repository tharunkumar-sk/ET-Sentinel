from __future__ import annotations

import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


def _ensure_utf8_stdout() -> None:
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


class SentinelAgent:
    def __init__(self):
        _ensure_utf8_stdout()
        self.name = "Sentinel Agent"
        self.logs: List[str] = []

        base_dir = Path(__file__).resolve().parent.parent
        sensational_file = base_dir / "data" / "sensational_words.json"
        trusted_file = base_dir / "data" / "trusted_sources.json"

        try:
            with sensational_file.open("r", encoding="utf-8") as f:
                self.sensational_words = json.load(f)
        except Exception:
            self.sensational_words = {
                "critical_flags": [],
                "high_flags": [],
                "medium_flags": [],
                "score_multipliers": {},
            }

        try:
            with trusted_file.open("r", encoding="utf-8") as f:
                trusted_data = json.load(f)
            self.trusted_sources = trusted_data.get("trusted_sources", [])
        except Exception:
            self.trusted_sources = []

        self.company_tokens = [
            "RELIANCE",
            "TCS",
            "INFY",
            "WIPRO",
            "HDFCBANK",
            "ICICIBANK",
            "SBIN",
            "BAJFINANCE",
            "HINDUNILVR",
            "ITC",
            "ADANIENT",
            "TATAMOTORS",
            "MARUTI",
            "SUNPHARMA",
            "TITAN",
            "ULTRACEMCO",
            "ASIANPAINT",
            "NESTLEIND",
            "POWERGRID",
            "NTPC",
            "ONGC",
            "COALINDIA",
            "JSWSTEEL",
            "TATASTEEL",
            "INFOSYS",
        ]

        self.company_alias_map = {
            "INFOSYS": "INFY",
        }

        self.regulators = ["SEBI", "RBI", "NSE", "BSE", "IRDAI", "PFRDA"]
        self.financial_terms = [
            "IPO",
            "FPO",
            "QIP",
            "F&O",
            "SIP",
            "mutual fund",
            "interest rate",
            "repo rate",
            "inflation",
            "GDP",
            "quarterly results",
            "dividend",
            "buyback",
            "merger",
            "acquisition",
            "stake sale",
        ]

    def _extract_entities(self, text: str) -> Dict[str, List[str]]:
        upper_text = text.upper()

        found_tickers: List[str] = []
        for token in self.company_tokens:
            pattern = rf"\b{re.escape(token)}\b"
            if re.search(pattern, upper_text):
                normalized = self.company_alias_map.get(token, token)
                yf_ticker = f"{normalized}.NS"
                if yf_ticker not in found_tickers:
                    found_tickers.append(yf_ticker)

        found_regulators: List[str] = []
        for reg in self.regulators:
            if re.search(rf"\b{re.escape(reg)}\b", upper_text):
                found_regulators.append(reg)

        found_terms: List[str] = []
        for term in self.financial_terms:
            if re.search(rf"\b{re.escape(term)}\b", text, flags=re.IGNORECASE):
                found_terms.append(term)

        amount_pattern = r"(?:₹\s?\d+[\d,]*(?:\.\d+)?(?:\s?(?:crore|lakh|cr|bn|m))?|\$\s?\d+[\d,]*(?:\.\d+)?|\b\d+(?:\.\d+)?%)"
        amounts = re.findall(amount_pattern, text, flags=re.IGNORECASE)

        date_patterns = [
            r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
            r"\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}\b",
            r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},\s+\d{4}\b",
            r"\b(?:today|tomorrow|yesterday|next week|this week|month end)\b",
        ]
        dates: List[str] = []
        for pattern in date_patterns:
            for item in re.findall(pattern, text, flags=re.IGNORECASE):
                if item not in dates:
                    dates.append(item)

        return {
            "tickers": found_tickers,
            "regulators": found_regulators,
            "financial_terms": found_terms,
            "amounts": amounts,
            "dates": dates,
        }

    def _fetch_article(self, url: str) -> Dict[str, str]:
        result = {
            "domain": "unknown",
            "content": "",
        }

        if not url:
            return result

        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower().replace("www.", "")
            result["domain"] = domain or "unknown"

            response = requests.get(url, timeout=5)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "lxml")
            title = (soup.title.string.strip() if soup.title and soup.title.string else "")

            meta_description = ""
            meta = soup.find("meta", attrs={"name": "description"}) or soup.find(
                "meta", attrs={"property": "og:description"}
            )
            if meta:
                meta_description = (meta.get("content") or "").strip()

            body_parts = []
            for p in soup.find_all("p"):
                p_text = p.get_text(" ", strip=True)
                if p_text:
                    body_parts.append(p_text)
            body = " ".join(body_parts)[:500]

            combined = " | ".join([part for part in [title, meta_description, body] if part]).strip()
            result["content"] = combined
        except Exception:
            result["content"] = ""

        return result

    def _is_trusted_domain(self, domain: str) -> bool:
        if not domain or domain == "unknown":
            return False
        domain = domain.lower()
        for item in self.trusted_sources:
            trusted = str(item.get("domain", "")).lower()
            if trusted and (domain == trusted or domain.endswith(f".{trusted}")):
                return True
        return False

    def analyze(self, headline: str, url: Optional[str] = None) -> Dict[str, Any]:
        print("🔍 Sentinel Agent: Initializing scan...")
        start_time = time.time()
        step_log: List[str] = []

        original_headline = "" if headline is None else str(headline)
        cleaned = re.sub(r"\s+", " ", original_headline).strip()
        step_log.append("Cleaned headline and normalized whitespace")

        print("🔍 Sentinel Agent: Extracting entities from headline...")
        entities = self._extract_entities(cleaned)
        print(f"🔍 Sentinel Agent: Found {len(entities['tickers'])} tickers: {entities['tickers']}")
        print(
            f"🔍 Sentinel Agent: Found {len(entities['regulators'])} regulators: {entities['regulators']}"
        )

        step_log.append(
            f"Extracted entities: {len(entities['tickers'])} tickers, {len(entities['regulators'])} regulators"
        )

        source_domain = "unknown"
        article_content = ""
        source_trusted = False

        if url:
            article = self._fetch_article(url)
            source_domain = article.get("domain", "unknown") or "unknown"
            article_content = article.get("content", "")
            source_trusted = self._is_trusted_domain(source_domain)
            step_log.append(f"Fetched article content from {source_domain}")
        else:
            step_log.append("No URL provided, skipped article fetch")

        processing_time_ms = int((time.time() - start_time) * 1000)
        print(f"🔍 Sentinel Agent: Scan complete in {processing_time_ms}ms")

        self.logs.extend(step_log)

        return {
            "agent": "Sentinel Agent",
            "headline": original_headline,
            "cleaned_headline": cleaned,
            "entities": {
                "tickers": entities["tickers"],
                "regulators": entities["regulators"],
                "financial_terms": entities["financial_terms"],
                "amounts": entities["amounts"],
                "dates": entities["dates"],
            },
            "source_url": url or "",
            "article_content": article_content or "",
            "source_trusted": source_trusted,
            "source_domain": source_domain or "unknown",
            "timestamp": datetime.now().isoformat(),
            "processing_time_ms": processing_time_ms,
            "log": step_log,
        }
