import os
import sys
import yaml
from pathlib import Path

from azure.identity import DefaultAzureCredential
from azure.ai.projects.models import PromptAgentDefinition
from azure.ai.projects import AIProjectClient
from azure.core.exceptions import HttpResponseError
from dotenv import load_dotenv

load_dotenv()

project_endpoint = os.getenv("PROJECT_ENDPOINT")
deployment_model_name = os.getenv("DEPLOYMENT_MODEL_NAME")

config_path = Path("config.yaml")
with open(config_path, "r") as file:
    config = yaml.safe_load(file)

def create_or_update_agent(
        project_client: AIProjectClient,
        deployment_model_name: str
) -> object:
    agent_name = config["agent_name"]
    system_prompt = config["system_prompt"]

    print(f"Processing agent: {agent_name}")

    try:
        print(f"Creating or updating agent: {agent_name}")
        agent = project_client.agents.create_version(
            agent_name=agent_name,
            definition=PromptAgentDefinition(
                model=deployment_model_name,
                instructions=system_prompt
            )
        )

        print(f"Agent created or updated successfully (ID: {agent.id})")

        return agent
    except HttpResponseError as e:
        print(f"Azure REST API Error: {e.message}")
        raise
    except Exception as e:
        print(f"Unexpected error: {e!s}")
        raise

def main() -> int:
    print("Starting agent deployment to Microsoft Foundry...")
    print("=" * 60)

    try:
        with (
            DefaultAzureCredential() as credential,
            AIProjectClient(endpoint=project_endpoint, credential=credential) as project_client
        ):
            print(f"Connected to Microsoft Foundry project at: {project_endpoint}")
            create_or_update_agent(project_client, deployment_model_name)
            print("Agent deployment completed successfully! ")
        return 0
    except Exception as e:  # noqa: BLE001
        print(f"Deployment failed: {e!s}")
        return 1

if __name__=="__main__":
    sys.exit(main())
