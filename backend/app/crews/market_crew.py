from typing import Callable, Optional, Any
from crewai import Agent, Task, Crew, Process, LLM
from app.agents.writer_agent import create_writer_agent
from app.config import settings
from app.tools.search_tools import TavilySearchTool
from app.tools.finance_tools import FinanceTool
from app.tools.wiki_tools import WikipediaTool


def run_market_analysis(
    query: str,
    step_callback: Optional[Callable] = None,
    task_callback: Optional[Callable] = None,
) -> Any:
    llm = LLM(model=settings.openai_model, api_key=settings.openai_api_key)

    search_tool = TavilySearchTool(api_key=settings.tavily_api_key)
    wiki_tool = WikipediaTool()
    finance_tool = FinanceTool()

    market_researcher = Agent(
        role="Market Research Specialist",
        goal="Research the current state, size, growth, and dynamics of the {query} market",
        backstory=(
            "You are a senior market research analyst with deep expertise in industry analysis. "
            "You gather comprehensive data on market size, CAGR, key drivers, restraints, and "
            "emerging trends from authoritative sources — always citing your data points."
        ),
        tools=[search_tool, wiki_tool],
        llm=llm,
        verbose=True,
        max_iter=5,
    )

    competitive_analyst = Agent(
        role="Competitive Intelligence Analyst",
        goal="Map the competitive landscape of the {query} market, identifying key players and strategic dynamics",
        backstory=(
            "You are a competitive intelligence expert who has mapped hundreds of markets for "
            "private equity and strategy consulting firms. You can identify market leaders, "
            "challengers, and disruptors, and you understand what drives competitive advantage "
            "in any industry. You back every claim with data and sources."
        ),
        tools=[search_tool, finance_tool],
        llm=llm,
        verbose=True,
        max_iter=5,
    )

    strategic_writer = create_writer_agent(llm)

    market_research_task = Task(
        description=(
            "Research the {query} market comprehensively:\n"
            "1. Current market size (USD) and projected CAGR\n"
            "2. Key market segments and sub-markets\n"
            "3. Geographic breakdown (leading regions and their share)\n"
            "4. Major demand drivers and growth tailwinds\n"
            "5. Key challenges and headwinds\n"
            "6. Recent market news and developments\n"
            "7. 3-5 year outlook and projections\n"
            "Cite all data points with URLs."
        ),
        expected_output=(
            "Comprehensive market overview with size, growth rate, segmentation, "
            "key drivers, challenges, and future outlook — all major statistics cited."
        ),
        agent=market_researcher,
    )

    competitive_task = Task(
        description=(
            "Map the competitive landscape of the {query} market:\n"
            "1. Top 5-7 companies with brief profiles (focus area, revenue range, differentiator)\n"
            "2. Market leader vs. challengers vs. niche players classification\n"
            "3. Key competitive dynamics (pricing pressure, innovation race, consolidation, etc.)\n"
            "4. Emerging disruptors or notable new entrants\n"
            "5. Recent M&A activity and strategic partnerships"
        ),
        expected_output=(
            "Competitive landscape map with top players, their positioning, "
            "key competitive dynamics, and notable M&A or strategic events."
        ),
        agent=competitive_analyst,
        context=[market_research_task],
    )

    report_task = Task(
        description=(
            "Write a comprehensive market analysis report for the {query} market.\n\n"
            "Use this exact markdown structure:\n\n"
            "# {query} Market Analysis\n\n"
            "## Executive Summary\n"
            "(Market size, growth rate, and key opportunity in 2-3 paragraphs)\n\n"
            "## Market Overview\n"
            "(Size, CAGR, segmentation, geographic breakdown)\n\n"
            "## Market Dynamics\n\n"
            "**Drivers:**\n- (3-4 bullet points)\n\n"
            "**Restraints:**\n- (3-4 bullet points)\n\n"
            "**Opportunities:**\n- (3-4 bullet points)\n\n"
            "## Competitive Landscape\n"
            "(Key players table: Company | Revenue/Valuation | Focus | Differentiator)\n"
            "(Follow with competitive dynamics narrative)\n\n"
            "## Investment & Strategic Implications\n"
            "(3-5 actionable insights for investors and strategists)\n\n"
            "## Outlook & Forecast\n"
            "(3-5 year projections, key scenarios — bull/base/bear)\n\n"
            "## Sources\n"
            "(Numbered list of all cited URLs)\n\n"
            "Tone: professional analyst report for investors and business strategists."
        ),
        expected_output=(
            "Complete market analysis report in markdown with all sections, "
            "data-driven competitive landscape table, strategic implications, and sources."
        ),
        agent=strategic_writer,
        context=[market_research_task, competitive_task],
    )

    crew = Crew(
        agents=[market_researcher, competitive_analyst, strategic_writer],
        tasks=[market_research_task, competitive_task, report_task],
        process=Process.sequential,
        step_callback=step_callback,
        task_callback=task_callback,
        verbose=True,
    )

    return crew.kickoff(inputs={"query": query})
