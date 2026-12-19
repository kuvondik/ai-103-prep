import asyncio
import os
import time

from agent_framework.foundry import FoundryAgent
from agent_framework.orchestrations import GroupChatBuilder, GroupChatState
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv

from configs.names import AGENT_NAMES

load_dotenv()

endpoint = os.getenv("PROJECT_ENDPOINT")


def load_agents(credential):
    return [
        FoundryAgent(
            project_endpoint=endpoint,
            agent_name=name,
            credential=credential,
        )
        for name in AGENT_NAMES
    ]


def create_workflow_agent(credential):
    agents = load_agents(credential)

    # agent selection algorithm: round robin
    def round_robin_selector(state: GroupChatState) -> str:
        participant_names = list(state.participants.keys())
        return participant_names[state.current_round % len(participant_names)]

    workflow = GroupChatBuilder(
        participants=agents,
        intermediate_output_from=agents,
        termination_condition=lambda conversation: len(conversation) >= 3,
        selection_func=round_robin_selector,
    ).build()

    return workflow.as_agent(name="workflow-agent")


async def main():
    async with DefaultAzureCredential() as credential:
        agent = create_workflow_agent(credential)

        print("\n✅ Writer Group Chat workflow is now active.")
        print("\nSYSTEM: Ask a question or type 'quit' to exit.")
        while True:
            try:
                user_input = (await asyncio.to_thread(input, "\nYOU: ")).strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting session...")
                break
            if not user_input:
                continue
            if user_input.lower() == "quit":
                print("\nSYSTEM: Goodbye!")
                break
            try:
                print("\nSYSTEM: Running workflow...")
                start = time.perf_counter()
                result = await agent.run(user_input)
                elapsed = time.perf_counter() - start

                # The result object from an agent run typically contains a text property
                final_text = getattr(result, "text", str(result))
                print(final_text)
                print(f"\n\nDone in {elapsed:.1f}s")
            except Exception as e:  # noqa: BLE001
                print(f"Error occurred: {e!s}")


if __name__ == "__main__":
    asyncio.run(main())