import json
import wikipediaapi

from langchain.tools import tool

wiki = wikipediaapi.Wikipedia(
    user_agent="SpotifyA2AResearchAgent/1.0",
    language="en"
)


@tool
def research_tool(query: str) -> str:
    """
    Retrieves factual information about a musical artist or album
    from Wikipedia.
    """

    page = wiki.page(query)

    if not page.exists():
        return json.dumps(
            {
                "success": False,
                "message": "No Wikipedia page found."
            },
            indent=4,
        )

    return json.dumps(
        {
            "success": True,
            "title": page.title,
            "summary": page.summary[:1500],      # Prevent massive outputs
            "url": page.fullurl,
        },
        indent=4,
    )


@tool
def summarize_research(research: str) -> str:
    """
    Takes research returned from Wikipedia and produces
    a concise summary for the final user response.
    """

    return research