import httpx

from a2a.client import (
    A2ACardResolver,
    ClientConfig,
    create_client,
)

from a2a.helpers import new_text_message
from a2a.types import (
    Role,
    SendMessageRequest,
)


async def ask_research_agent(query: str):

    timeout = httpx.Timeout(
        timeout=60.0,   # overall ceiling per request
        connect=10.0,   # time to establish the connection
    )

    async with httpx.AsyncClient(timeout=timeout) as http_client:

        resolver = A2ACardResolver(
            httpx_client=http_client,
            base_url="http://127.0.0.1:9999",
        )

        card = await resolver.get_agent_card()

        client = await create_client(
            agent=card,
            client_config=ClientConfig(
                streaming=False,
                httpx_client=http_client,  # reuse the timeout-configured client
            ),
        )

        request = SendMessageRequest(
            message=new_text_message(
                query,
                role=Role.ROLE_USER,
            )
        )

        response = ""

        async for chunk in client.send_message(request):
            print("\n========== CLIENT RECEIVED ==========")
            print(chunk)
            response += str(chunk)

        await client.close()

        return response