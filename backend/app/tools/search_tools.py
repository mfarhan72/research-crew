from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool


class SearchInput(BaseModel):
    query: str = Field(description="The search query to look up on the internet")


class TavilySearchTool(BaseTool):
    name: str = "tavily_web_search"
    description: str = (
        "Search the internet for current, up-to-date information. Use this to find "
        "recent news, company information, financial data, market trends, and anything "
        "that requires live web data."
    )
    args_schema: Type[BaseModel] = SearchInput
    api_key: str = ""

    def _run(self, query: str) -> str:
        from tavily import TavilyClient

        try:
            client = TavilyClient(api_key=self.api_key)
            response = client.search(
                query=query,
                max_results=5,
                include_answer=True,
                include_raw_content=False,
            )
            parts = []
            if response.get("answer"):
                parts.append(f"Summary: {response['answer']}\n")
            for r in response.get("results", []):
                parts.append(
                    f"Title: {r.get('title', 'N/A')}\n"
                    f"URL: {r.get('url', '')}\n"
                    f"Content: {r.get('content', '')[:400]}"
                )
            return "\n\n---\n\n".join(parts) if parts else "No results found."
        except Exception as e:
            return f"Search failed: {e}"
