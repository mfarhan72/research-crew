from crewai import Agent


def create_analyst_agent(llm, finance_tool, search_tool) -> Agent:
    return Agent(
        role="Financial Intelligence Specialist",
        goal=(
            "Extract and analyze key financial metrics for {query}, providing quantitative "
            "insights on revenue, market cap, margins, growth, and overall financial health"
        ),
        backstory=(
            "You are a CFA-certified analyst with a decade in investment banking and equity "
            "research. You've covered hundreds of companies across multiple sectors and know "
            "exactly which financial metrics matter for each business model. For public companies "
            "you pull live data; for private companies you triangulate from press releases, "
            "funding announcements, and industry benchmarks."
        ),
        tools=[finance_tool, search_tool],
        llm=llm,
        verbose=True,
        max_iter=5,
        max_rpm=10,
    )


def create_market_agent(llm, search_tool) -> Agent:
    return Agent(
        role="Market Intelligence Expert",
        goal=(
            "Identify {query}'s competitive landscape, market position, key rivals, "
            "and SWOT highlights to give a full picture of competitive dynamics"
        ),
        backstory=(
            "You are a strategic intelligence expert who has mapped competitive landscapes "
            "for top consulting firms. You understand how to identify market leaders, "
            "disruptors, and niche players, and how to assess what truly differentiates "
            "winning companies. You always back competitive claims with data and sources."
        ),
        tools=[search_tool],
        llm=llm,
        verbose=True,
        max_iter=5,
        max_rpm=10,
    )
