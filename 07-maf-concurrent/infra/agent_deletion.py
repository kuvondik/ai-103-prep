import os
import sys
from pathlib import Path

import yaml
from azure.ai.projects import AIProjectClient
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


# ============================================
# Agent Deletion
# ============================================

def delete_agents(project_client: AIProjectClient):
    count = 0
    for agent_config in config["agents"]:
        name = AgentName(agent_config["name"]).value
        try:
            project_client.agents.delete(agent_name=name)
            print(f"🗑️ Deleted {name}")
            count += 1
        except Exception as e:  # noqa: BLE001
            print(f"⚠️ Could not delete {name}: {e!s}")

    return count

def main() -> int:
    print("\n🚨 Starting agent deletion...")
    print("=" * 60)
  
    try:
        with DefaultAzureCredential() as credential, \
             AIProjectClient(endpoint=project_endpoint, credential=credential) as project_client:
            print(f"🛜 Connected to Microsoft Foundry project at: {project_endpoint}")
            count = delete_agents(project_client)
            print("=" * 60)
            print(f"🏁 Finished: {count} agents deleted.\n")
        return 0
    except Exception as e:  # noqa: BLE001
        print(f"❌ Deletion failed: {e!s}")
        return 1


if __name__=="__main__":
    sys.exit(main())
