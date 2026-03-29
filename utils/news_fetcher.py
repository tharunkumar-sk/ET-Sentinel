from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlparse
from typing import Dict, Any, List

import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent


class NewsData:
    def __init__(self) -> None:
        base_dir = Path(__file__).resolve().parent.parent
        self.sample_file = base_dir / "data" / "sample_headlines.json"
        self.trusted_file = base_dir / "data" / "trusted_sources.json"

        try:
            with self.trusted_file.open("r", encoding="utf-8") as f:
                trusted = json.load(f)
            self.trusted_domains = {
                item.get("domain", "").lower()
                for item in trusted.get("trusted_sources", [])
                if item.get("domain")
            }
        except Exception:
            self.trusted_domains = set()

        self.social_domains = {
            "twitter.com",
            "x.com",
            "t.co",
            "facebook.com",
            "fb.com",
            "instagram.com",
            "wa.me",
            "whatsapp.com",
            "t.me",
            "telegram.me",
        }

    def get_sample_headlines(self) -> List[str]:
        try:
            with self.sample_file.open("r", encoding="utf-8") as f:
                data = json.load(f)
            return [item.get("headline", "") for item in data if item.get("headline")]
        except Exception:
            return []

    def get_headline_by_id(self, id: int) -> Dict[str, Any]:
        try:
            with self.sample_file.open("r", encoding="utf-8") as f:
                data = json.load(f)
            for item in data:
                if int(item.get("id", -1)) == int(id):
                    return item
            return {}
        except Exception:
            return {}

    def fetch_article(self, url: str) -> Dict[str, Any]:
        parsed = urlparse(url or "")
        domain = parsed.netloc.lower().replace("www.", "")

        empty_result = {
            "title": "",
            "meta_description": "",
            "body_text": "",
            "author": "",
            "publish_date": "",
            "domain": domain or "",
        }

        if not url:
            return empty_result

        try:
            ua = UserAgent()
            headers = {
                "User-Agent": ua.random,
                "Accept-Language": "en-US,en;q=0.9",
            }
            response = requests.get(url, headers=headers, timeout=8)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "lxml")

            title = ""
            if soup.title and soup.title.string:
                title = soup.title.string.strip()

            meta_description = ""
            desc_tag = soup.find("meta", attrs={"name": "description"}) or soup.find(
                "meta", attrs={"property": "og:description"}
            )
            if desc_tag:
                meta_description = (desc_tag.get("content") or "").strip()

            author = ""
            author_tag = soup.find("meta", attrs={"name": "author"}) or soup.find(
                "meta", attrs={"property": "article:author"}
            )
            if author_tag:
                author = (author_tag.get("content") or "").strip()

            publish_date = ""
            date_tag = (
                soup.find("meta", attrs={"property": "article:published_time"})
                or soup.find("meta", attrs={"name": "pubdate"})
                or soup.find("time")
            )
            if date_tag:
                publish_date = (date_tag.get("content") or date_tag.get_text() or "").strip()

            body_parts = []
            for p in soup.find_all("p"):
                text = p.get_text(" ", strip=True)
                if text:
                    body_parts.append(text)
            body_text = " ".join(body_parts)[:1000]

            return {
                "title": title,
                "meta_description": meta_description,
                "body_text": body_text,
                "author": author,
                "publish_date": publish_date,
                "domain": domain,
            }
        except Exception:
            return empty_result

    def classify_source(self, url: str) -> str:
        try:
            domain = urlparse(url or "").netloc.lower().replace("www.", "")
            if not domain:
                return "UNKNOWN"

            if any(domain == social or domain.endswith(f".{social}") for social in self.social_domains):
                return "SOCIAL_MEDIA"

            if any(domain == trusted or domain.endswith(f".{trusted}") for trusted in self.trusted_domains):
                return "TRUSTED"

            news_indicators = {
                "news",
                "times",
                "economictimes",
                "financial",
                "business",
                "market",
                "moneycontrol",
                "bloomberg",
                "reuters",
                "mint",
                "cnbc",
            }
            if any(ind in domain for ind in news_indicators):
                return "NEWS"

            return "UNKNOWN"
        except Exception:
            return "UNKNOWN"
