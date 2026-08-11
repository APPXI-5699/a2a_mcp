import asyncio
import json

import streamlit as st

from dataagent.data_agent import build_data_agent
from dataagent.client import ask_research_agent

st.set_page_config(page_title="Spotify A2A Assistant")

st.title("🎵 Spotify Multi-Agent Assistant")

question = st.text_input(
    "Ask a question about the Spotify dataset"
)


async def run_data_agent(query: str, on_stage=None):

    if on_stage:
        on_stage("Contacting Data Agent...")

    if on_stage:
        on_stage("Data Agent accessing MCP server...")

    agent = await build_data_agent()

    if on_stage:
        on_stage("Running Data Agent...")

    return await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": query
                }
            ]
        }
    )


if st.button("Submit"):

    if not question.strip():

        st.warning("Enter a question.")

        st.stop()

    with st.status("Contacting Data Agent...", expanded=True) as status:

        response = asyncio.run(
            run_data_agent(
                question,
                on_stage=lambda msg: status.update(label=msg),
            )
        )

        raw_output = response["messages"][-1].content

        try:

            parsed = json.loads(raw_output)

        except Exception:

            st.error("Data Agent returned invalid JSON.")

            st.code(raw_output)

            st.stop()

        status.update(
            label="Data Agent Finished",
            state="complete"
        )

    st.subheader("📊 Data Analysis")

    st.write(parsed["answer"])

    if parsed["needs_research"]:

        with st.status("Contacting Research Agent...", expanded=True) as status:

            research = asyncio.run(
                ask_research_agent(
                    parsed["research_query"]
                )
            )

            status.update(
                label="Research Complete",
                state="complete"
            )

        st.subheader("🔍 Research")

        st.write(research)

        st.subheader("✅ Final Answer")

        st.write(
            f"""
{parsed["answer"]}

---

{research}
"""
        )