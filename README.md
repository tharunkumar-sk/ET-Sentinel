# 🛡️ ET Sentinel — Financial Misinformation Risk Engine

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red)
![LangChain](https://img.shields.io/badge/LangChain-Enabled-green)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🎯 One-Line Description
AI-powered multi-agent system that detects financial misinformation and
protects India's 14 crore retail investors in real time.

## 🏆 ET Gen AI Hackathon 2026 — Problem Statement #6
This project is built for ET Gen AI Hackathon 2026 under Problem Statement #6:
preventing financial misinformation from triggering irrational retail decisions,
panic selling, and manipulative market behavior.

## 📖 The Problem
India has more than 14 crore retail investor accounts, and social media now
amplifies unverified market headlines within minutes. Sensational claims around
regulators, central bank decisions, and large-cap stocks can trigger emotional
trading before official confirmations are available.

False financial narratives create measurable downside. A manipulated rumor can
cause sharp intraday drawdowns, spread to WhatsApp and Telegram groups, and
lead to copycat trading behavior. This causes temporary dislocation in liquidity,
price discovery noise, and avoidable retail losses.

Traditional fact-checking is too slow for market cycles measured in seconds.
Investors need a real-time assistant that can parse language, verify source
credibility, compare claims with trusted financial facts, and provide immediate,
actionable guidance before trades are placed.

## 💡 Our Solution
ET Sentinel is a 4-agent real-time risk engine designed to detect misinformation,
score investor risk, estimate market impact, and generate clear action alerts.

```text
┌─────────────────────────────────────────────────────────────────┐
│                    ET SENTINEL PIPELINE                          │
├──────────────┬──────────────┬──────────────┬────────────────────┤
│   SENTINEL   │   VERIFIER   │ RISK SCORER  │   DISPATCHER       │
│   AGENT      │   AGENT      │   AGENT      │   AGENT            │
├──────────────┼──────────────┼──────────────┼────────────────────┤
│ • Monitor    │ • RAG Check  │ • Sentiment  │ • Alert Gen        │
│ • Extract    │ • Fact Check │ • Market     │ • Recommend        │
│ • Entities   │ • Red Flags  │ • Score 0-100│ • Dispatch         │
└──────────────┴──────────────┴──────────────┴────────────────────┘
      │               │               │               │
      └───────────────┴───────────────┴───────────────┘
                     INPUT → OUTPUT (< 3 seconds)
```

## 🚀 Quick Start
```bash
git clone https://github.com/YOUR_USERNAME/ET-Sentinel
cd ET-Sentinel
pip install -r requirements.txt
streamlit run app.py
```

## 🛠️ Tech Stack
| Layer | Tools |
|---|---|
| App UI | Streamlit |
| Agent Orchestration | Python classes (multi-agent pipeline) |
| Verification | SentenceTransformers + FAISS + curated financial facts |
| NLP Signals | TextBlob sentiment + rule-based red-flag scanner |
| Data | Yahoo Finance (yfinance), requests, BeautifulSoup |
| Reporting | JSON audit trail + formatted alert output |

## 📊 Impact Model
We model potential misinformation impact with a conservative retail exposure equation:

$$
I = N \times E \times P \times A
$$

Where:
- $N$ = exposed investors
- $E$ = engagement fraction
- $P$ = participation-to-trade fraction
- $A$ = average ticket size

Example scenario for a viral misinformation event:
- $N = 100,000$ investors
- $E = 0.40$
- $P = 0.18$
- $A = ₹75,000$

Then:

$$
I = 100000 \times 0.40 \times 0.18 \times 75000 = ₹540,000,000
$$

So potential influenced trading volume is approximately $₹54$ crore from one rumor cycle.

If ET Sentinel blocks or delays 60% of high-risk actions:

$$
Saved\ Exposure = 0.60 \times ₹54\ \text{crore} = ₹32.4\ \text{crore}
$$

At ecosystem scale, repeated prevention across multiple events materially reduces
panic-driven execution, protects retail capital, and improves trust in market
communication quality.

## 🎥 Demo
[Watch Demo Video](link_placeholder)

## 👥 Team
- Tharunkumar S K — Product & Multi-Agent Pipeline
- Abinash V — Verification, Risk Logic, and Market Data Integration
- Yugendar K — Streamlit UX, Alerting, and Audit Trail

## 📄 License
MIT
