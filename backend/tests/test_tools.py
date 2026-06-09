import pytest
from unittest.mock import patch, MagicMock
from app.tools.finance_tools import FinanceTool
from app.tools.wiki_tools import WikipediaTool
from app.tools.search_tools import TavilySearchTool


class TestFinanceTool:
    def test_formats_valid_ticker(self):
        mock_info = {
            "longName": "Apple Inc.",
            "sector": "Technology",
            "industry": "Consumer Electronics",
            "marketCap": 3_000_000_000_000,
            "totalRevenue": 400_000_000_000,
            "revenueGrowth": 0.05,
            "grossMargins": 0.45,
            "operatingMargins": 0.30,
            "profitMargins": 0.25,
            "trailingPE": 28.5,
            "trailingEps": 6.42,
            "fiftyTwoWeekHigh": 198.0,
            "fiftyTwoWeekLow": 124.0,
            "fullTimeEmployees": 164_000,
        }
        tool = FinanceTool()
        with patch("yfinance.Ticker") as mock_ticker:
            mock_ticker.return_value.info = mock_info
            result = tool._run("AAPL")
        assert "Apple Inc." in result
        assert "$3.00T" in result or "$3000.00B" in result or "3.00" in result
        assert "28.5" in result

    def test_invalid_ticker_returns_message(self):
        tool = FinanceTool()
        with patch("yfinance.Ticker") as mock_ticker:
            mock_ticker.return_value.info = {}
            result = tool._run("INVALID999")
        assert "No data" in result or "invalid" in result.lower()


class TestWikipediaTool:
    def test_successful_lookup(self):
        tool = WikipediaTool()
        with patch("wikipedia.search", return_value=["Apple Inc."]):
            mock_page = MagicMock()
            mock_page.title = "Apple Inc."
            mock_page.url = "https://en.wikipedia.org/wiki/Apple_Inc."
            mock_page.summary = "Apple Inc. is an American multinational technology company."
            with patch("wikipedia.page", return_value=mock_page):
                result = tool._run("Apple")
        assert "Apple Inc." in result
        assert "https://en.wikipedia.org" in result

    def test_no_results(self):
        tool = WikipediaTool()
        with patch("wikipedia.search", return_value=[]):
            result = tool._run("xyznonexistent123")
        assert "No Wikipedia results" in result


class TestTavilySearchTool:
    def test_formats_results(self):
        mock_response = {
            "answer": "Apple is a technology company.",
            "results": [
                {
                    "title": "Apple Inc.",
                    "url": "https://apple.com",
                    "content": "Apple designs consumer electronics.",
                }
            ],
        }
        tool = TavilySearchTool(api_key="test-key")
        with patch("tavily.TavilyClient") as mock_client:
            mock_client.return_value.search.return_value = mock_response
            result = tool._run("Apple Inc")
        assert "Apple is a technology company" in result
        assert "https://apple.com" in result

    def test_handles_search_error(self):
        tool = TavilySearchTool(api_key="bad-key")
        with patch("tavily.TavilyClient") as mock_client:
            mock_client.return_value.search.side_effect = Exception("API error")
            result = tool._run("test query")
        assert "Search failed" in result
