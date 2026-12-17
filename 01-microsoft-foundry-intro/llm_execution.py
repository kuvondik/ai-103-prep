import os
import asyncio
import yaml
from pathlib import Path
from openai import AsyncOpenAI
from azure.identity.aio import DefaultAzureCredential, get_bearer_token_provider
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

# Configuration & initialization
config_path = Path("config.yaml")
with open(config_path, "r") as file:
    config = yaml.safe_load(file)

endpoint = os.getenv("OPENAI_ENDPOINT")
model_deployment_name = os.getenv("MODEL_DEPLOYMENT_NAME")
token_scope = "https://ai.azure.com/.default"

credential = DefaultAzureCredential()
token_provider = get_bearer_token_provider(credential, token_scope)

client = AsyncOpenAI(base_url=endpoint, 
                     api_key=token_provider)

# Run LLM
async def ask_ai(prompt: str,
                 system_prompt: Optional[str] = None ,
                 previous_response_id: Optional[str] = None) -> str:
    response_id = None

    stream = await client.responses.create(
        model=model_deployment_name,
        instructions=system_prompt,
        input=prompt,
        previous_response_id=previous_response_id,
        stream=True)

    async for event in stream:
        if event.type == "response.output_text.delta":
            print(event.delta, end="")
        elif event.type == "response.completed":
            response_id = event.response.id

    return response_id

# Main Loop
async def main():
    last_response_id = None
    instructions = config["system_prompt"]
    print("Assistant: Enter a prompt or type 'quit' to exit.")

    while True:
        try:
            input_text = input("\nYou: ").strip()
        except(EOFError, KeyboardInterrupt):
            print("Exiting...")
            break

        if not input_text:
            continue

        if input_text.lower() == "quit":
            print("Assistant: Goodbye!")
            break

        print("\nAssistant: ")
        last_response_id = await ask_ai(input_text, instructions, last_response_id)


if __name__ == "__main__":
    asyncio.run(main())