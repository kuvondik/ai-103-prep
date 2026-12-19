import os
import sys
import time
from pathlib import Path

import yaml
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    AgentVersionDetails,
    PromptAgentDefinition,
)
from azure.core.exceptions import HttpResponseError
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

from configs.names import AgentName

load_dotenv()

# ============================================
# Configuration
# ============================================

project_endpoint = os.getenv("PROJECT_ENDPOINT")
deployment_model_name = os.getenv("DEPLOYMENT_MODEL_NAME")

config_path = Path("configs/config.yaml")
with open(config_path, "r") as file:
    config = yaml.safe_load(file)


# A recently (re)created project can intermittently answer "Project not found"
# for a while, and the SDK does not retry 404s on its own.
MAX_ATTEMPTS = 6


# ============================================
# Agent Creation
# ============================================

def create_or_update_agent(
    project_client: AIProjectClient,
    deployment_model_name: str,
    agent_config: dict
) -> AgentVersionDetails:
    name = AgentName(agent_config["name"]).value
    instructions = agent_config["instructions"]

    print(f"\n🤖 Creating or updating agent: {name}")

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            agent = project_client.agents.create_version(
                agent_name=name,
                definition=PromptAgentDefinition(
                    model=deployment_model_name,
                    instructions=instructions,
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
            
            print(f"🛜 Connected to Microsoft Foundry project at: {project_endpoint}")
            agents = {}
            for agent_config in config["agents"]:
                agents[agent_config["name"]] = create_or_update_agent(
                    project_client,
                    deployment_model_name,
                    agent_config
                )
            print("=" * 60)
            print(f"🏁 Finished: {len(agents)} agents created or updated.\n")
        
        return 0
    except Exception as e:  # noqa: BLE001
        print(f"❌ Deployment failed: {e!s}")
        return 1


if __name__=="__main__":
    sys.exit(main())
