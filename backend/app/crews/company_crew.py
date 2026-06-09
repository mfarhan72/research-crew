from typing import Callable, Optional, Any
from crewai import Task, Crew, Process, LLM
from app.agents.research_agent import create_research_agent
from app.agents.analyst_agent import create_analyst_agent, create_market_agent
from app.agents.writer_agent import create_writer_agent
from app.config import settings
from app.tools.search_tools import TavilySearchTool
from app.tools.finance_tools import FinanceTool
from app.tools.wiki_tools import WikipediaTool


def run_company_research(
    query: str,
    step_callback: Optional[Callable] = None,
    task_callback: Optional[Callable] = None,
) -> Any:
    llm = LLM(model=settings.openai_model, api_key=settings.openai_api_key)

    search_tool = TavilySearchTool(api_key=settings.tavily_api_key)
    finance_tool = FinanceTool()
    wiki_tool = WikipediaTool()

    research_agent = create_research_agent(llm, search_tool, wiki_tool)
    analyst_agent = create_analyst_agent(llm, finance_tool, search_tool)
    market_agent = create_market_agent(llm, search_tool)
    writer_agent = create_writer_agent(llm)

    research_task = Task(
        description=(
            "Research {query} thoroughly. Gather:\n"
            "1. Company background (founding year, HQ, mission, employee count)\n"
            "2. Core products and services\n"
            "3. Leadership team (CEO, key executives and their backgrounds)\n"
            "4. Recent significant news and developments (last 6-12 months)\n"
            "5. Any notable milestones, partnerships, controversies, or pivots\n"
            "Cite the URL source for each key fact you include."
        ),
        expected_output=(
            "A detailed research summary covering company background, products/services, "
            "leadership, recent news, and notable events — every major claim cited with a URL."
        ),
        agent=research_agent,
    )

    financial_task = Task(
        description=(
            "Analyze the financial profile of {query}. Provide:\n"
            "1. Revenue figures and growth trajectory (last 2-3 years if available)\n"
            "2. Market capitalization (public) or last known valuation (private)\n"
            "3. Key financial ratios (P/E, gross margin, operating margin, net margin)\n"
            "4. Profitability status and cash flow assessment\n"
            "5. Funding history or recent financial events\n"
            "For public companies, first determine the correct stock ticker, "
            "then use the financial data tool. For private companies, search for funding rounds."
        ),
        expected_output=(
            "Financial snapshot with: revenue figures, growth rate, key ratios, "
            "market cap or valuation, and a one-paragraph financial health assessment."
        ),
        agent=analyst_agent,
        context=[research_task],
    )

    market_task = Task(
        description=(
            "Conduct competitive intelligence on {query}. Identify:\n"
            "1. Top 3-5 direct competitors (name + one-sentence positioning)\n"
            "2. Market size and growth rate of the industry\n"
            "3. {query}'s key competitive advantages (2-3 bullet points)\n"
            "4. Key vulnerabilities or competitive threats (2-3 bullet points)\n"
            "5. Market positioning: premium vs value, niche vs broad, etc."
        ),
        expected_output=(
            "Competitive landscape report: top competitors, market overview, "
            "{query}'s strengths and weaknesses, and overall market positioning."
        ),
        agent=market_agent,
        context=[research_task, financial_task],
    )

    report_task = Task(
        description=(
            "Write a professional intelligence report for {query} using all the research gathered.\n\n"
            "Use this exact markdown structure:\n\n"
            "# {query} — Intelligence Report\n\n"
            "## Executive Summary\n"
            "(2-3 paragraphs: what they do, why they matter, key takeaway for decision-makers)\n\n"
            "## Company Overview\n"
            "(Background, core products/services, leadership, key company facts)\n\n"
            "## Financial Snapshot\n"
            "(Revenue, growth, key metrics — use a markdown table if data allows; "
            "close with a financial health assessment paragraph)\n\n"
            "## Competitive Landscape\n"
            "(Market position, top competitors, strengths vs. weaknesses)\n\n"
            "## Key Opportunities & Risks\n\n"
            "**Opportunities:**\n"
            "- (3-4 bullet points)\n\n"
            "**Risks:**\n"
            "- (3-4 bullet points)\n\n"
            "## Sources\n"
            "(Numbered list of all source URLs cited throughout the report)\n\n"
            "Write for a C-suite or investor audience. Be clear, data-driven, and insightful. "
            "Every factual claim should be traceable to a source in the Sources section."
        ),
        expected_output=(
            "A complete professional intelligence report in markdown with all sections, "
            "backed by research data, and a numbered sources list."
        ),
        agent=writer_agent,
        context=[research_task, financial_task, market_task],
    )

    crew = Crew(
        agents=[research_agent, analyst_agent, market_agent, writer_agent],
        tasks=[research_task, financial_task, market_task, report_task],
        process=Process.sequential,
        step_callback=step_callback,
        task_callback=task_callback,
        verbose=True,
    )

    return crew.kickoff(inputs={"query": query})
