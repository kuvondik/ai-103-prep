import asyncio
import os
import signal

from azure.ai.projects.aio import AIProjectClient
from azure.identity.aio import DefaultAzureCredential
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()


endpoint = os.getenv("PROJECT_ENDPOINT")
agent_name = os.getenv("AGENT_NAME")
agent_version = os.getenv("AGENT_VERSION")
agent_ref = {
    "agent_reference": {
        "name": agent_name,
        "version": agent_version,
        "type": "agent_reference"
    }
}

def read_prompt() -> str:
    # asyncio.run turns Ctrl+C into task cancellation, which cannot interrupt input().
    # Restore the default handler while waiting, so that it raises KeyboardInterrupt.
    previous_handler = signal.signal(signal.SIGINT, signal.default_int_handler)
    try:
        return input("\nYou: ").strip()
    finally:
        signal.signal(signal.SIGINT, previous_handler)

async def ask_agent(
    openai_client: AsyncOpenAI,
    prompt: str,
    conversation_id: str | None,
    agent_ref: dict = agent_ref
):
    stream = await openai_client.responses.create(
        conversation=conversation_id,
        input=prompt,
        extra_body=agent_ref,
        stream=True
    )

    print("\nAGENT: ", end="", flush=True)
    async for event in stream:
        if event.type == "response.output_text.delta":
            print(event.delta, end="", flush=True)
        elif event.type == "response.failed":
            error = event.response.error
            details = f"{error.code}: {error.message}" if error else "no details"
            print(f"\n[Response failed] {details}")
        elif event.type == "response.incomplete":
            incomplete = event.response.incomplete_details
            reason = incomplete.reason if incomplete else "no details"
            print(f"\n[Response incomplete] {reason}")
        elif event.type == "error":
            print(f"\n[Stream error] {event.code}: {event.message}")


async def main():
    async with( 
        DefaultAzureCredential() as credential,
        AIProjectClient(endpoint=endpoint, credential=credential) as project_client
    ):
        openai_client = project_client.get_openai_client()
        conversation = await openai_client.conversations.create()
        conversation_id = conversation.id

        print(f"Conversation started. (ID: {conversation_id})")
        print("AGENT: Ask me python related questions or type 'quit' to exit.")

        while True:
            try:
                user_input = read_prompt()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting session...")
                break

            if not user_input:
                continue
            if user_input == "quit":
                print("AGENT: Goodbye!")
                break

            try:
                await ask_agent(
                    openai_client=openai_client,
                    prompt=user_input,
                    conversation_id=conversation_id)
            except Exception as e:
                print(f"Error occurred: {e!s}")
                raise



if __name__ == "__main__":
    asyncio.run(main())