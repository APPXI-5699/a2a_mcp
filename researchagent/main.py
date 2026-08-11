import uvicorn

from starlette.applications import Starlette

from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import (
    create_agent_card_routes,
    create_jsonrpc_routes,
)
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
)

from researchagent.agent_executor import ResearchAgentExecutor


artist_skill = AgentSkill(
    id="artist_research",
    name="Artist Research",
    description=(
        "Research musical artists including biography, genres, "
        "career, awards and famous songs."
    ),
    input_modes=["text/plain"],
    output_modes=["text/plain"],
)

album_skill = AgentSkill(
    id="album_research",
    name="Album Research",
    description=(
        "Research albums including release history, musical style, "
        "critical reception and significance."
    ),
    input_modes=["text/plain"],
    output_modes=["text/plain"],
)


agent_card = AgentCard(
    name="Spotify Research Agent",

    description=(
        "Provides factual research about musical artists and albums. "
        "Specializes in biographies, careers, genres, awards, "
        "album history and critical reception."
    ),

    version="1.1.0",

    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],

    capabilities=AgentCapabilities(
        streaming=True
    ),

    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            url="http://127.0.0.1:9999",
            protocol_version="1.0",
        )
    ],

    skills=[
        artist_skill,
        album_skill,
    ],
)



handler = DefaultRequestHandler(
    agent_executor=ResearchAgentExecutor(),
    task_store=InMemoryTaskStore(),
    agent_card=agent_card,
)




routes = []

routes.extend(
    create_agent_card_routes(agent_card)
)

routes.extend(
    create_jsonrpc_routes(handler, "/")
)

app = Starlette(routes=routes)


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=9999,
    )