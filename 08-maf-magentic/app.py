import asyncio
import os
import time

from agent_framework.foundry import FoundryAgent
from agent_framework.orchestrations import MagenticBuilder
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv

from configs.names import PARTICIPANT_AGENT_NAMES, AgentName

load_dotenv()

endpoint = os.getenv("PROJECT_ENDPOINT")

# A Magentic workflow accepts a single task and cannot be run again once it has answered,
# so each chat turn gets a new workflow and earlier turns travel inside the task text.
FOLLOW_UP_TASK = """Conversation so far:
{history}

Latest message from the user:
{message}

Respond to the latest message, using the conversation for context. Your team members cannot
see this conversation, so copy anything they need (such as quiz questions and the user's
answers) into your instructions to them."""

def load_participant_agents(credential):
    return [
        FoundryAgent(
            project_endpoint=endpoint,
            agent_name=name,
            credential=credential,
        )
        for name in PARTICIPANT_AGENT_NAMES
    ]

def load_manager_agent(credential):
    return FoundryAgent(
        project_endpoint=endpoint,
        agent_name=AgentName.MANAGER_AGENT,
        credential=credential
    )

def create_workflow_agent(credential):
    manager_agent = load_manager_agent(credential)
    participant_agents = load_participant_agents(credential)

    workflow = MagenticBuilder(
        manager_agent=manager_agent,
        participants=participant_agents,
        max_round_count=10,
        max_stall_count=3,
    ).build()

    return workflow.as_agent(name="study-coach-agent")

async def main():
    async with DefaultAzureCredential() as credential:
        
        agent = create_workflow_agent(credential)

        print("\n✅ Exam Study Coach workflow is now active.")
        print("\nSYSTEM: Choose an exam topic or type 'quit' to exit.")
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