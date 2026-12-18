import asyncio
import os
import time

from agent_framework.foundry import FoundryAgent
from agent_framework.orchestrations import ConcurrentBuilder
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
            name=name,
            credential=credential,
        )
        for name in AGENT_NAMES
    ]

async def create_workflow(credential):
    agents = load_agents(credential)
    workflow = ConcurrentBuilder(participants=agents).build()

    return workflow

async def main():
    async with DefaultAzureCredential() as credential:
        workflow = await create_workflow(credential)

        print("\n✅ Exam Preparation workflow is now active.")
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
                events = await workflow.run(user_input)
                elapsed = time.perf_counter() - start
                
                final = events.get_outputs()[0]
                sections = {m.author_name: m.text for m in final.messages if m.author_name}

                for name in AGENT_NAMES:
                    print(f"\n{sections.get(name, '(no output)')}\n")
                print(f"Done in {elapsed:.1f}s with {len(AGENT_NAMES)} agents in parallel")

            except Exception as e:
                print(f"Error occurred: {e!s}")
                raise

if __name__ == "__main__":
    asyncio.run(main())