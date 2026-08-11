
from a2a.helpers import (
    get_message_text,
    new_task_from_user_message,
    new_text_message,
    new_text_part,
)

from a2a.server.agent_execution import AgentExecutor
from a2a.server.tasks import TaskUpdater
from a2a.types import TaskState

from researchagent.research_agent import research_agent


class ResearchAgentExecutor(AgentExecutor):

    async def execute(self, context, event_queue):
        
        task = context.current_task or new_task_from_user_message(context.message)

        print("Task created")

        if not context.current_task:
            await event_queue.enqueue_event(task)

        updater = TaskUpdater(
            event_queue,
            task.id,
            task.context_id,
        )

        query = get_message_text(context.message)

        print("Received Query:")
        print(query)

        try:
            print("Calling LangChain agent...")

            response = research_agent.invoke(
                {
                    "messages": [
                        {
                            "role": "user",
                            "content": query,
                        }
                    ]
                }
            )

            print("LLM Finished")

            result = response["messages"][-1].content

            print(result)

            await updater.add_artifact(
                [new_text_part(result)]
            )

            print("Artifact sent")

            await updater.update_status(
                TaskState.TASK_STATE_COMPLETED,
                new_text_message("Done"),
            )

            print("Task Completed")

        except Exception as e:
            print(f"Research agent failed: {e}")

            # Always emit a terminal status, even on failure, so the
            # client's event stream is guaranteed to close instead of
            # hanging until timeout.
            await updater.update_status(
                TaskState.TASK_STATE_FAILED,
                new_text_message(f"Research agent error: {e}"),
            )
            raise

    async def cancel(self, *_):
        raise NotImplementedError()