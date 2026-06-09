from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool


class FinanceInput(BaseModel):
    ticker: str = Field(description="Stock ticker symbol (e.g., AAPL, MSFT, GOOGL, NVDA)")


class FinanceTool(BaseTool):
    name: str = "get_financial_data"
    description: str = (
        "Retrieve real-time financial data for publicly traded companies by stock ticker. "
        "Returns revenue, market cap, P/E ratio, gross margin, and other key metrics. "
        "You must know the correct ticker symbol before using this tool."
    )
    args_schema: Type[BaseModel] = FinanceInput

    def _run(self, ticker: str) -> str:
        try:
            import yfinance as yf

            stock = yf.Ticker(ticker.upper().strip())
            info = stock.info
            if not info or info.get("quoteType") == "NONE":
                return f"No data found for ticker: {ticker}. It may be invalid or delisted."

            def fmt_billions(val):
                return f"${val / 1e9:.2f}B" if val else "N/A"

            def fmt_pct(val):
                return f"{val * 100:.1f}%" if val else "N/A"

            metrics = {
                "Company": info.get("longName", ticker),
                "Sector": info.get("sector", "N/A"),
                "Industry": info.get("industry", "N/A"),
                "Market Cap": fmt_billions(info.get("marketCap")),
                "Revenue (TTM)": fmt_billions(info.get("totalRevenue")),
                "Revenue Growth (YoY)": fmt_pct(info.get("revenueGrowth")),
                "Gross Margin": fmt_pct(info.get("grossMargins")),
                "Operating Margin": fmt_pct(info.get("operatingMargins")),
                "Net Profit Margin": fmt_pct(info.get("profitMargins")),
                "P/E Ratio (TTM)": f"{info['trailingPE']:.1f}" if info.get("trailingPE") else "N/A",
                "EPS (TTM)": f"${info['trailingEps']:.2f}" if info.get("trailingEps") else "N/A",
                "52-Week High": f"${info['fiftyTwoWeekHigh']:.2f}" if info.get("fiftyTwoWeekHigh") else "N/A",
                "52-Week Low": f"${info['fiftyTwoWeekLow']:.2f}" if info.get("fiftyTwoWeekLow") else "N/A",
                "Employees": f"{info['fullTimeEmployees']:,}" if info.get("fullTimeEmployees") else "N/A",
            }
            lines = "\n".join(f"{k}: {v}" for k, v in metrics.items())
            return f"Financial Data for {ticker.upper()}:\n\n{lines}"
        except Exception as e:
            return f"Failed to retrieve financial data for '{ticker}': {e}"
