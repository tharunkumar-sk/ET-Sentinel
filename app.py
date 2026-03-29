import json
import os
import time
from datetime import datetime

import streamlit as st

from agents import SentinelAgent, VerifierAgent, RiskScorerAgent, DispatcherAgent
from utils import MarketData, NewsData, ReportGenerator


st.set_page_config(
    page_title="ET Sentinel 🛡️",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
<style>
.risk-critical { background: #7f1d1d; color: white; padding: 8px 16px;
                 border-radius: 6px; font-weight: bold; }
.risk-high     { background: #dc2626; color: white; padding: 8px 16px;
                 border-radius: 6px; font-weight: bold; }
.risk-medium   { background: #d97706; color: white; padding: 8px 16px;
                 border-radius: 6px; font-weight: bold; }
.risk-low      { background: #059669; color: white; padding: 8px 16px;
                 border-radius: 6px; font-weight: bold; }
.agent-card    { background: #1e1245; padding: 16px; border-radius: 8px;
                 border: 1px solid #3b2f6e; margin-bottom: 10px; }
.metric-box    { text-align: center; padding: 12px; background: #160d30;
                 border-radius: 8px; border: 1px solid #7c3aed; }
</style>
""",
    unsafe_allow_html=True,
)


if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False
if "results" not in st.session_state:
    st.session_state.results = {}
if "agents_initialized" not in st.session_state:
    with st.spinner("🤖 Loading ET Sentinel AI agents..."):
        st.session_state.sentinel = SentinelAgent()
        st.session_state.verifier = VerifierAgent()
        st.session_state.scorer = RiskScorerAgent()
        st.session_state.dispatcher = DispatcherAgent()
        st.session_state.market_data = MarketData()
        st.session_state.news_data = NewsData()
        st.session_state.report_generator = ReportGenerator()
        st.session_state.agents_initialized = True


st.sidebar.markdown("# 🛡️ ET Sentinel")
st.sidebar.markdown("**Financial Misinformation Risk Engine**")
st.sidebar.markdown("*Powered by Multi-Agent AI | ET Markets*")
st.sidebar.divider()

st.sidebar.markdown("### 📈 Live Market")
try:
    market = st.session_state.market_data.get_nifty_snapshot()
    col1, col2 = st.sidebar.columns(2)
    col1.metric("NIFTY 50", f"{market['nifty_price']:,.0f}", f"{market['nifty_change']:+.2f}%")
    col2.metric("SENSEX", f"{market['sensex_price']:,.0f}", f"{market['sensex_change']:+.2f}%")
except Exception:
    st.sidebar.info("Market data loading...")

st.sidebar.divider()
st.sidebar.markdown("### 🤖 The 4 Agents")
st.sidebar.markdown(
    """
**🔍 Sentinel** — Monitors & extracts entities
**✅ Verifier** — RAG-based fact checking
**📊 Risk Scorer** — Market impact analysis
**📢 Dispatcher** — Personalized alert generation
"""
)

st.sidebar.divider()
st.sidebar.markdown("**ET Gen AI Hackathon 2026**")
st.sidebar.markdown("Team: Tharunkumar S K | Abinash V | Yugendar K")
st.sidebar.markdown("Problem Statement #6")


tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["🔍 Analyze News", "📊 Agent Results", "🚨 Alert Output", "📈 Market Dashboard", "📋 Audit Trail"]
)

with tab1:
    st.markdown("## 🛡️ ET Sentinel — Financial Misinformation Risk Engine")
    st.markdown("*AI-powered protection for India's 14 crore retail investors*")

    col1, col2 = st.columns([2, 1])

    with col1:
        news_data = st.session_state.news_data
        samples = news_data.get_sample_headlines()
        sample_options = ["-- Type your own headline --"] + samples
        selected_sample = st.selectbox("📋 Choose a sample headline to test:", sample_options)

        default_text = "" if selected_sample == sample_options[0] else selected_sample

        headline_input = st.text_area(
            "📰 Or paste any financial news headline here:",
            value=default_text,
            height=100,
            placeholder='e.g. "BREAKING: Reliance to shut down Jio — SEBI investigating fraud"',
        )

        url_input = st.text_input(
            "🔗 Article URL (optional — for source verification):",
            placeholder="https://economictimes.com/...",
        )

    with col2:
        st.markdown("### ⚡ What ET Sentinel checks:")
        st.markdown(
            """
- ✅ Sensational language
- ✅ Source credibility
- ✅ RAG fact verification
- ✅ Live stock impact
- ✅ Sentiment analysis
- ✅ SEBI/NSE cross-check
"""
        )

    if st.button("🚀 RUN ET SENTINEL ANALYSIS", type="primary", use_container_width=True):
        if not headline_input.strip():
            st.error("Please enter a headline to analyze!")
        else:
            results = {}

            with st.status("🔍 Running ET Sentinel Multi-Agent Analysis...", expanded=True) as status:
                st.write("🔍 **Sentinel Agent** — Scanning and extracting entities...")
                start = time.time()
                results["sentinel"] = st.session_state.sentinel.analyze(headline_input, url_input or None)
                st.write(
                    f"   ✅ Found {len(results['sentinel']['entities']['tickers'])} tickers, "
                    f"{len(results['sentinel']['entities']['regulators'])} regulators "
                    f"({int((time.time()-start)*1000)}ms)"
                )

                st.write("✅ **Verifier Agent** — Cross-checking against trusted sources...")
                start = time.time()
                results["verifier"] = st.session_state.verifier.verify(results["sentinel"])
                st.write(
                    f"   ✅ Confidence: {results['verifier']['confidence_score']:.0%} | "
                    f"Red flags: {results['verifier']['red_flag_count']} "
                    f"({int((time.time()-start)*1000)}ms)"
                )

                st.write("📊 **Risk Scorer** — Calculating market impact...")
                start = time.time()
                results["risk"] = st.session_state.scorer.score(results["sentinel"], results["verifier"])
                st.write(
                    f"   ✅ Risk Score: {results['risk']['risk_score']}/100 — "
                    f"{results['risk']['risk_level']} "
                    f"({int((time.time()-start)*1000)}ms)"
                )

                st.write("📢 **Dispatcher Agent** — Generating investor alert...")
                start = time.time()
                results["dispatcher"] = st.session_state.dispatcher.dispatch(
                    results["sentinel"], results["verifier"], results["risk"]
                )
                st.write(
                    f"   ✅ Alert {results['dispatcher']['alert_id']} dispatched to "
                    f"{len(results['dispatcher']['notification_channels'])} channels "
                    f"({int((time.time()-start)*1000)}ms)"
                )

                status.update(label="✅ Analysis Complete!", state="complete")

            st.session_state.results = results
            st.session_state.analysis_done = True
            st.success("🎉 Analysis complete! Check the tabs below for detailed results.")
            st.rerun()

with tab2:
    if not st.session_state.analysis_done:
        st.info("👆 Run an analysis first using the 'Analyze News' tab")
    else:
        r = st.session_state.results

        cols = st.columns(4)
        risk = r["risk"]
        cols[0].metric("Risk Score", f"{risk['risk_score']}/100")
        cols[1].metric("Risk Level", risk["risk_level"])
        cols[2].metric("Verified", "✅ YES" if r["verifier"]["verified"] else "❌ NO")
        cols[3].metric("Confidence", f"{r['verifier']['confidence_score']:.0%}")

        st.divider()

        with st.expander("🔍 AGENT 1 — Sentinel Agent Results", expanded=True):
            s = r["sentinel"]
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Entities Extracted:**")
                st.markdown(f"📈 **Stocks:** {', '.join(s['entities']['tickers']) or 'None'}")
                st.markdown(f"🏛️ **Regulators:** {', '.join(s['entities']['regulators']) or 'None'}")
                st.markdown(f"💰 **Amounts:** {', '.join(s['entities']['amounts']) or 'None'}")
                st.markdown(f"📝 **Financial Terms:** {', '.join(s['entities']['financial_terms']) or 'None'}")
            with c2:
                st.markdown(f"**Source:** {s['source_domain']}")
                st.markdown(f"**Source Trusted:** {'✅ Yes' if s['source_trusted'] else '❌ No'}")
                st.markdown(f"**Processed at:** {s['timestamp']}")
                st.markdown(f"**Processing time:** {s['processing_time_ms']}ms")

        with st.expander("✅ AGENT 2 — Verifier Agent Results", expanded=True):
            v = r["verifier"]
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**Verification:** {'✅ VERIFIED' if v['verified'] else '❌ NOT VERIFIED'}")
                st.markdown("**Confidence Score:**")
                st.progress(v["confidence_score"], text=f"{v['confidence_score']:.0%}")
                st.markdown(f"**Semantic Similarity:** {v['semantic_similarity']:.3f}")
                st.markdown(f"**Source Credibility:** {v['source_credibility']}")
            with c2:
                st.markdown(f"**Summary:** {v['verification_summary']}")
                if v["red_flags"]:
                    st.markdown("**🚩 Red Flags:**")
                    for flag in v["red_flags"]:
                        color = "🔴" if flag["severity"] == "CRITICAL" else "🟡" if flag["severity"] == "HIGH" else "🟠"
                        st.warning(f"{color} **{flag['word']}** — {flag['severity']}")
                else:
                    st.success("✅ No red flags detected")

        with st.expander("📊 AGENT 3 — Risk Scorer Results", expanded=True):
            rs = r["risk"]
            c1, c2, c3 = st.columns(3)
            c1.metric("Risk Score", f"{rs['risk_score']}/100")
            c2.metric("Sentiment", rs["sentiment_label"])
            c3.metric("Subjectivity", f"{rs['subjectivity']:.0%}")

            color_map = {"LOW": "#059669", "MEDIUM": "#d97706", "HIGH": "#dc2626", "CRITICAL": "#7f1d1d"}
            color = color_map.get(rs["risk_level"], "#7c3aed")
            st.markdown(
                f'<div style="background:{color};color:white;padding:12px 20px;'
                f'border-radius:8px;font-size:18px;font-weight:bold;text-align:center;">'
                f'{rs["risk_emoji"]} {rs["risk_level"]} RISK — {rs["risk_score"]}/100</div>',
                unsafe_allow_html=True,
            )
            st.markdown("")
            st.markdown(f"**Market Impact:** {rs['market_impact_estimate']}")

            if rs["market_data"]:
                st.markdown("**Live Market Data:**")
                for ticker, data in rs["market_data"].items():
                    if data.get("price"):
                        delta_color = "normal" if data.get("change_percent", 0) >= 0 else "inverse"
                        st.metric(
                            label=ticker,
                            value=f"₹{data['price']:,.2f}",
                            delta=f"{data.get('change_percent', 0):+.2f}%",
                            delta_color=delta_color,
                        )

        with st.expander("📢 AGENT 4 — Dispatcher Results", expanded=True):
            d = r["dispatcher"]
            st.markdown(f"**Alert ID:** `{d['alert_id']}`")
            st.markdown(f"**Dispatched to:** {' | '.join(d['notification_channels'])}")
            st.markdown(f"**Recommendation:** {d['recommendation']}")
            st.markdown("**Investor Actions:**")
            for i, action in enumerate(d["investor_actions"], 1):
                st.markdown(f"{i}. {action}")

with tab3:
    if not st.session_state.analysis_done:
        st.info("👆 Run an analysis first")
    else:
        r = st.session_state.results
        d = r["dispatcher"]
        rs = r["risk"]

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Risk Score", f"{rs['risk_score']}/100")
        c2.metric("Risk Level", rs["risk_level"])
        c3.metric("Confidence", f"{r['verifier']['confidence_score']:.0%}")
        c4.metric("Sentiment", rs["sentiment_label"])

        st.divider()

        if rs["risk_level"] == "CRITICAL":
            st.error(f"🚨 CRITICAL RISK ALERT\n\n{d['summary']}")
        elif rs["risk_level"] == "HIGH":
            st.error(f"🔴 HIGH RISK ALERT\n\n{d['summary']}")
        elif rs["risk_level"] == "MEDIUM":
            st.warning(f"⚠️ MEDIUM RISK ALERT\n\n{d['summary']}")
        else:
            st.success(f"✅ LOW RISK\n\n{d['summary']}")

        st.markdown("### 📋 Full Alert Text (Copy to share):")
        st.code(d["alert_text"], language=None)

        st.markdown("### 📱 Alert Dispatched To:")
        cols = st.columns(len(d["notification_channels"]))
        icons = {
            "ET Markets App": "📱",
            "Email Notification": "📧",
            "SMS Alert": "💬",
            "SEBI Report Queue": "🏛️",
        }
        for i, channel in enumerate(d["notification_channels"]):
            cols[i].success(f"{icons.get(channel, '📨')} {channel}")

with tab4:
    st.markdown("### 📈 Live Indian Market Dashboard")

    try:
        md = st.session_state.market_data

        snapshot = md.get_nifty_snapshot()
        c1, c2 = st.columns(2)
        c1.metric("🔵 NIFTY 50", f"{snapshot['nifty_price']:,.2f}", f"{snapshot['nifty_change']:+.2f}%")
        c2.metric("🟠 SENSEX", f"{snapshot['sensex_price']:,.2f}", f"{snapshot['sensex_change']:+.2f}%")

        st.divider()

        st.markdown("### 🏆 Top 10 Indian Stocks")
        stock_data = md.get_multiple_stocks(list(MarketData.TOP_INDIAN_STOCKS.keys()))

        rows = []
        for ticker, data in stock_data.items():
            if not data.get("error"):
                rows.append(
                    {
                        "Stock": data.get("name", ticker),
                        "Ticker": ticker,
                        "Price (₹)": f"₹{data.get('price', 0):,.2f}",
                        "Change": f"{data.get('change_percent', 0):+.2f}%",
                        "Volume": f"{data.get('volume', 0):,}",
                    }
                )

        if rows:
            import pandas as pd

            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("Market data temporarily unavailable")
    except Exception as e:
        st.error(f"Market data error: {e}")

    st.caption("Live data powered by Yahoo Finance · Refreshes on each analysis")

with tab5:
    if not st.session_state.analysis_done:
        st.info("👆 Run an analysis first")
    else:
        st.markdown("### 🔍 Complete Agent Audit Trail")
        st.markdown("*Every decision made by every agent — fully transparent*")

        r = st.session_state.results

        agents_info = [
            ("🔍 Sentinel", r["sentinel"]["processing_time_ms"]),
            ("✅ Verifier", r["verifier"]["processing_time_ms"]),
            ("📊 Risk Scorer", r["risk"]["processing_time_ms"]),
            ("📢 Dispatcher", r["dispatcher"]["processing_time_ms"]),
        ]

        st.markdown("**⏱️ Processing Timeline:**")
        cols = st.columns(4)
        for i, (name, ms) in enumerate(agents_info):
            cols[i].metric(name, f"{ms}ms")

        st.divider()

        st.markdown("**📄 Complete JSON Audit Trail:**")
        audit = {
            "analysis_id": r["dispatcher"]["alert_id"],
            "timestamp": r["sentinel"]["timestamp"],
            "headline": r["sentinel"]["headline"],
            "agents": {
                "sentinel": r["sentinel"],
                "verifier": r["verifier"],
                "risk_scorer": r["risk"],
                "dispatcher": {k: v for k, v in r["dispatcher"].items() if k != "alert_text"},
            },
            "final_verdict": {
                "risk_level": r["risk"]["risk_level"],
                "risk_score": r["risk"]["risk_score"],
                "verified": r["verifier"]["verified"],
                "recommendation": r["risk"]["recommendation"],
            },
        }

        st.json(audit)
        st.download_button(
            "⬇️ Download Audit Trail (JSON)",
            data=json.dumps(audit, indent=2, default=str),
            file_name=f"et_sentinel_audit_{r['dispatcher']['alert_id']}.json",
            mime="application/json",
        )
