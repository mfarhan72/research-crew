from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool


class WikiInput(BaseModel):
    query: str = Field(description="The topic, company, or entity to look up on Wikipedia")


class WikipediaTool(BaseTool):
    name: str = "wikipedia_lookup"
    description: str = (
        "Look up factual background information on Wikipedia. Best for company history, "
        "founding details, biographies, and well-established facts. Not suitable for "
        "recent events (use web search instead)."
    )
    args_schema: Type[BaseModel] = WikiInput

    def _run(self, query: str) -> str:
        try:
            import wikipedia

            wikipedia.set_lang("en")
            results = wikipedia.search(query, results=3)
            if not results:
                return f"No Wikipedia results found for: {query}"
            try:
                page = wikipedia.page(results[0], auto_suggest=False)
                return f"Wikipedia: {page.title}\nURL: {page.url}\n\n{page.summary[:2000]}"
            except wikipedia.exceptions.DisambiguationError as e:
                page = wikipedia.page(e.options[0], auto_suggest=False)
                return f"Wikipedia: {page.title}\nURL: {page.url}\n\n{page.summary[:2000]}"
        except Exception as e:
            return f"Wikipedia lookup failed: {e}"
