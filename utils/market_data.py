from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Any

import yfinance as yf


class MarketData:
    TOP_INDIAN_STOCKS = {
        "RELIANCE.NS": "Reliance Industries",
        "TCS.NS": "Tata Consultancy Services",
        "INFY.NS": "Infosys",
        "HDFCBANK.NS": "HDFC Bank",
        "WIPRO.NS": "Wipro",
        "ICICIBANK.NS": "ICICI Bank",
        "SBIN.NS": "State Bank of India",
        "BAJFINANCE.NS": "Bajaj Finance",
        "TATAMOTORS.NS": "Tata Motors",
        "ITC.NS": "ITC Limited",
    }

    def get_stock_price(self, ticker: str) -> Dict[str, Any]:
        try:
            tk = yf.Ticker(ticker)
            info = tk.info or {}
            hist = tk.history(period="2d")

            if hist is None or hist.empty:
                raise ValueError("No historical data returned")

            close_prices = hist["Close"].dropna().tolist() if "Close" in hist else []
            if not close_prices:
                raise ValueError("No close price data available")

            current_price = float(close_prices[-1])
            previous_close = float(close_prices[-2]) if len(close_prices) > 1 else float(
                info.get("previousClose") or current_price
            )

            change = current_price - previous_close
            change_percent = (change / previous_close * 100) if previous_close else 0.0

            volume = int(info.get("volume") or 0)
            market_cap = int(info.get("marketCap") or 0)

            return {
                "ticker": ticker,
                "name": info.get("shortName") or self.TOP_INDIAN_STOCKS.get(ticker, ticker),
                "price": current_price,
                "previous_close": previous_close,
                "change": change,
                "change_percent": change_percent,
                "volume": volume,
                "market_cap": market_cap,
                "pe_ratio": info.get("trailingPE"),
                "week_52_high": info.get("fiftyTwoWeekHigh"),
                "week_52_low": info.get("fiftyTwoWeekLow"),
                "last_updated": datetime.now().isoformat(),
                "error": None,
            }
        except Exception as exc:
            return {
                "ticker": ticker,
                "error": str(exc),
                "price": None,
            }

    def get_nifty_snapshot(self) -> Dict[str, Any]:
        nifty = self.get_stock_price("^NSEI")
        sensex = self.get_stock_price("^BSESN")

        return {
            "nifty_price": nifty.get("price") or 0.0,
            "nifty_change": nifty.get("change_percent") or 0.0,
            "sensex_price": sensex.get("price") or 0.0,
            "sensex_change": sensex.get("change_percent") or 0.0,
            "timestamp": datetime.now().isoformat(),
        }

    def get_multiple_stocks(self, tickers: List[str]) -> Dict[str, Dict[str, Any]]:
        results: Dict[str, Dict[str, Any]] = {}
        for ticker in tickers:
            results[ticker] = self.get_stock_price(ticker)
        return results

    def get_market_summary(self) -> Dict[str, Any]:
        top_five = list(self.TOP_INDIAN_STOCKS.keys())[:5]
        stocks = self.get_multiple_stocks(top_five)
        snapshot = self.get_nifty_snapshot()

        return {
            "timestamp": datetime.now().isoformat(),
            "indices": {
                "nifty": {
                    "price": snapshot["nifty_price"],
                    "change_percent": snapshot["nifty_change"],
                },
                "sensex": {
                    "price": snapshot["sensex_price"],
                    "change_percent": snapshot["sensex_change"],
                },
            },
            "top_stocks": stocks,
        }
