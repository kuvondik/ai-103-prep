import os
import sys
import time
from pathlib import Path

import yaml
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    AgentVersionDetails,
    MemorySearchPreviewTool,
    MemoryStoreDefaultDefinition,
    MemoryStoreDetails,
    PromptAgentDefinition,
)
from azure.core.exceptions import HttpResponseError
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

# ============================================
# Configuration
# ============================================

project_endpoint = os.getenv("PROJECT_ENDPOINT")
llm_model_name = os.getenv("LLM_MODEL_DEPLOYMENT_NAME")
embedding_model_name = os.getenv("EMBEDDING_MODEL_DEPLOYMENT_NAME")
memory_store_name = os.getenv("MEMORY_STORE_NAME")

config_path = Path("config.yaml")
with open(config_path, "r") as file:
    config = yaml.safe_load(file)


# ============================================
# Memory Store Creation
# ============================================

def get_or_create_memory_store(
    project_client: AIProjectClient,
    store_name: str
) -> MemoryStoreDetails:
    print(f"🧠 Checking Memory Store: {store_name}")

    try:
        memory_store = project_client.beta.memory_stores.get(store_name)
        print("ℹ️ Memory store has been found!")
        return memory_store

    except HttpResponseError as e:
        if e.status_code == 404:
            print("✨ Creating new Memory Store...")
            memory_definition = MemoryStoreDefaultDefinition(
                chat_model=llm_model_name,
                embedding_model=embedding_model_name
            )
            memory_store = project_client.beta.memory_stores.create(
                name=store_name,
                definition=memory_definition,
                description="Agent long-term user preference memory store"
            )
            print("✅ Memory Store created!")
            return memory_store
        else:
            raise


# ============================================
# Agent Creation
# ============================================

# A recently (re)created project can intermittently answer "Project not found"
# for a while, and the SDK does not retry 404s on its own.
MAX_ATTEMPTS = 6

def create_or_update_agent(
    project_client: AIProjectClient,
    llm_model_name: str,
    memory_store_name: str,
    agent_config: dict
) -> AgentVersionDetails:
    name = agent_config["name"]
    instructions = agent_config["instructions"]

    print(f"\n🤖 Creating or updating agent: {name}")

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            memory_tool = MemorySearchPreviewTool(
                memory_store_name=memory_store_name,
                scope="{{$userId}}"
            )
            agent = project_client.agents.create_version(
                agent_name=name,
                definition=PromptAgentDefinition(
                    model=llm_model_name,
                    instructions=instructions,
                    tools = [memory_tool]
                )
            )

            print(f"✅ Agent created or updated successfully (ID: {agent.id})")
            return agent

        except HttpResponseError as e:
            transient = e.status_code == 404 and "Project not found" in e.message
            if not transient or attempt == MAX_ATTEMPTS:
                print(f"❌ Azure REST API Error: {e.message}")
                raise

            delay = 5 * attempt
            print(f"⏳ Project not found (attempt {attempt}/{MAX_ATTEMPTS}), retrying in {delay}s...")
            time.sleep(delay)

        except Exception as e:
            print(f"❌ Unexpected error: {e!s}")
            raise


def main() -> int:
    print("\n🚀 Starting agent deployment to Microsoft Foundry...")
    print("=" * 60)
  
    try:
        with DefaultAzureCredential() as credential, \
             AIProjectClient(endpoint=project_endpoint, credential=credential) as project_client:
            # Memory Store
            memory_store = get_or_create_memory_store(
                project_client,
                memory_store_name
            )

            print(f"🛜 Connected to Microsoft Foundry project at: {project_endpoint}")
            agents = {}
            for agent_config in config["agents"]:
                agents[agent_config["name"]] = create_or_update_agent(
                    project_client,
                    llm_model_name,
                    memory_store.name,
                    agent_config
                )
            print("=" * 60)
            print("🏁 Finished!\n")
        
        return 0
    except Exception as e:  # noqa: BLE001
        print(f"❌ Deployment failed: {e!s}")
        return 1


if __name__=="__main__":
    sys.exit(main())
