from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


def _ensure_utf8_stdout() -> None:
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


class VerifierAgent:
    def __init__(self):
        _ensure_utf8_stdout()
        base_dir = Path(__file__).resolve().parent.parent
        sensational_file = base_dir / "data" / "sensational_words.json"
        trusted_file = base_dir / "data" / "trusted_sources.json"

        self.logs: List[str] = []

        try:
            with sensational_file.open("r", encoding="utf-8") as f:
                self.sensational_words = json.load(f)
        except Exception:
            self.sensational_words = {
                "critical_flags": [],
                "high_flags": [],
                "medium_flags": [],
                "score_multipliers": {
                    "critical_flags": 20,
                    "high_flags": 10,
                    "medium_flags": 5,
                },
            }

        try:
            with trusted_file.open("r", encoding="utf-8") as f:
                trusted = json.load(f)
            self.trusted_domains = {
                x.get("domain", "").lower() for x in trusted.get("trusted_sources", []) if x.get("domain")
            }
        except Exception:
            self.trusted_domains = set()

        self.statements = self._build_trusted_statements()

        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        embeddings = self.model.encode(self.statements, normalize_embeddings=True)
        self.embedding_matrix = np.array(embeddings, dtype="float32")

        dim = self.embedding_matrix.shape[1]
        self.index = faiss.IndexFlatIP(dim)
        self.index.add(self.embedding_matrix)

        print(f"✅ Verifier Agent: Knowledge base loaded with {len(self.statements)} trusted statements")

    def _build_trusted_statements(self) -> List[str]:
        return [
            "NSE India is the National Stock Exchange, a regulated financial exchange",
            "BSE is one of Asia's oldest stock exchanges and is regulated in India",
            "SEBI is the Securities and Exchange Board of India, the market regulator",
            "RBI sets repo rate and monetary policy for India",
            "Quarterly results must be filed with BSE and NSE within 45 days",
            "Insider trading is illegal and monitored by SEBI",
            "F&O trading is regulated and allowed on NSE and BSE",
            "Mutual funds are regulated by SEBI under SEBI Mutual Funds Regulations",
            "Listed companies must disclose material events to stock exchanges",
            "Corporate announcements should be published through exchange filings",
            "RBI monetary policy decisions are announced on scheduled policy dates",
            "SEBI issues circulars and consultation papers on investor protection",
            "Nifty 50 tracks 50 major listed companies on NSE",
            "Sensex tracks 30 major listed companies on BSE",
            "Buybacks require board and regulatory disclosures",
            "Dividends are announced by company boards and communicated officially",
            "IPO allotment and listing processes follow SEBI guidelines",
            "Credit policy and inflation data influence bond and equity markets",
            "Exchange circulars are authoritative notices for market participants",
            "Stock exchanges monitor unusual price and volume movement",
            "RBI and SEBI do not announce major changes through anonymous social posts",
            "Official financial policy communication appears on regulator websites",
            "Rumors about market-wide bans should be checked against official notifications",
            "Trading halts are exchange-controlled and publicly announced",
            "Promoters must disclose pledge and stake changes within regulatory timelines",
            "Analyst opinions are not equivalent to verified regulatory facts",
            "Market manipulation including pump and dump is prohibited under Indian law",
            "False or misleading investment claims can violate securities regulations",
            "Economic Times is a prominent financial news publication in India",
            "Reuters and Bloomberg are widely used global financial news references",
        ]

    def _scan_red_flags(self, headline: str) -> Tuple[List[Dict[str, Any]], int, int]:
        red_flags: List[Dict[str, Any]] = []
        suspicion_score = 0
        critical_count = 0

        mapping = [
            ("critical_flags", "CRITICAL"),
            ("high_flags", "HIGH"),
            ("medium_flags", "MEDIUM"),
        ]

        for key, severity in mapping:
            words = self.sensational_words.get(key, [])
            multiplier = self.sensational_words.get("score_multipliers", {}).get(key, 0)
            for word in words:
                idx = headline.upper().find(word.upper())
                if idx != -1:
                    red_flags.append({"word": word, "severity": severity, "position": idx})
                    suspicion_score += multiplier
                    if severity == "CRITICAL":
                        critical_count += 1

        red_flags.sort(key=lambda x: x["position"])
        return red_flags, suspicion_score, critical_count

    def _semantic_similarity(self, headline: str) -> Tuple[float, List[str]]:
        query = self.model.encode([headline], normalize_embeddings=True)
        query_vec = np.array(query, dtype="float32")
        scores, indices = self.index.search(query_vec, 3)

        top_scores = scores[0].tolist() if len(scores) else [0.0, 0.0, 0.0]
        top_idx = indices[0].tolist() if len(indices) else [0, 1, 2]

        facts = [self.statements[i] for i in top_idx]
        avg_similarity = float(np.mean(top_scores)) if top_scores else 0.0
        avg_similarity = max(0.0, min(1.0, avg_similarity))

        return avg_similarity, facts

    def verify(self, sentinel_output: Dict[str, Any]) -> Dict[str, Any]:
        print("✅ Verifier Agent: Starting cross-verification...")
        start_time = time.time()
        log: List[str] = []

        headline = str(sentinel_output.get("cleaned_headline") or sentinel_output.get("headline") or "")
        total_patterns = (
            len(self.sensational_words.get("critical_flags", []))
            + len(self.sensational_words.get("high_flags", []))
            + len(self.sensational_words.get("medium_flags", []))
        )
        print(f"✅ Verifier Agent: Checking {total_patterns} sensational word patterns...")

        red_flags, suspicion_score, critical_count = self._scan_red_flags(headline)
        print(f"✅ Verifier Agent: Red flags found: {red_flags}")
        log.append(f"Detected {len(red_flags)} red flags with suspicion score {suspicion_score}")

        semantic_similarity, top_facts = self._semantic_similarity(headline)
        print(f"✅ Verifier Agent: Semantic similarity score: {semantic_similarity:.3f}")
        log.append(f"Semantic similarity computed: {semantic_similarity:.3f}")

        source_trusted = bool(sentinel_output.get("source_trusted", False))
        source_domain = str(sentinel_output.get("source_domain", "unknown") or "unknown").lower()

        source_adj = 0.0
        source_cred = "UNKNOWN"

        social_patterns = {"t.co", "fb.com", "wa.me", "twitter.com", "x.com", "facebook.com"}

        if source_trusted:
            source_adj += 0.2
            source_cred = "HIGH"
        elif source_domain == "unknown" or not source_domain:
            source_adj -= 0.2
            source_cred = "UNKNOWN"
        elif any(source_domain == s or source_domain.endswith(f".{s}") for s in social_patterns):
            source_adj -= 0.35
            source_cred = "LOW"
        elif any(source_domain == t or source_domain.endswith(f".{t}") for t in self.trusted_domains):
            source_adj += 0.2
            source_cred = "HIGH"
        else:
            source_adj -= 0.05
            source_cred = "MEDIUM"

        confidence = 0.5
        confidence += semantic_similarity * 0.3
        confidence += source_adj
        confidence -= len(red_flags) * 0.08
        confidence -= critical_count * 0.15
        confidence = max(0.0, min(1.0, confidence))

        verified = confidence > 0.55

        if semantic_similarity > 0.6:
            basis = "Headline aligns with known financial facts"
        elif semantic_similarity < 0.3:
            basis = "Headline has weak alignment with known trusted facts"
        else:
            basis = "Headline has partial alignment with known facts"

        verification_summary = (
            f"{basis}; source credibility is {source_cred}; "
            f"{len(red_flags)} red flag(s) detected; confidence {confidence:.2f}."
        )

        processing_time_ms = int((time.time() - start_time) * 1000)
        print(f"✅ Verifier Agent: Final confidence: {confidence:.3f} | Verified: {verified}")

        self.logs.extend(log)

        return {
            "agent": "Verifier Agent",
            "verified": verified,
            "confidence_score": round(float(confidence), 2),
            "red_flags": red_flags,
            "red_flag_count": len(red_flags),
            "semantic_similarity": float(round(semantic_similarity, 3)),
            "top_similar_facts": top_facts,
            "source_credibility": source_cred,
            "verification_summary": verification_summary,
            "trusted_source_match": source_trusted,
            "processing_time_ms": processing_time_ms,
            "log": log,
        }
