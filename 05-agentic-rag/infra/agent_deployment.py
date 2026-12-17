import os
import sys
from pathlib import Path

import yaml
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    AgentVersionDetails,
    FileSearchTool,
    PromptAgentDefinition,
    RaiConfig,
)
from azure.core.exceptions import HttpResponseError
from azure.identity import DefaultAzureCredential
from azure.mgmt.cognitiveservices import CognitiveServicesManagementClient
from azure.mgmt.cognitiveservices.models import (
    ContentLevel,
    RaiPolicy,
    RaiPolicyContentFilter,
    RaiPolicyContentSource,
    RaiPolicyMode,
    RaiPolicyProperties,
)
from dotenv import load_dotenv

load_dotenv()

# ============================================
# Configuration
# ============================================

project_endpoint = os.getenv("PROJECT_ENDPOINT")
deployment_model_name = os.getenv("DEPLOYMENT_MODEL_NAME")
subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
resource_group_name = os.getenv("AZURE_RESOURCE_GROUP")
foundry_name = os.getenv("FOUNDRY_NAME")
knowledge_base_folder = os.getenv("KNOWLEDGE_BASE_FOLDER")

config_path = Path("config.yaml")
with open(config_path, "r") as file:
    config = yaml.safe_load(file)

# ============================================
# RAI Policy Creation
# ============================================

def create_or_update_rai_policy(
    credential: DefaultAzureCredential,
    subscription_id: str,
    resource_group_name: str,
    account_name: str,
    config: dict,
) -> str:
    """Creates or updates a custom RAI Policy programmatically using the Azure Management SDK.

    Returns the full ARM Resource ID of the created policy.
    """

    policy_name = config["guardrails"]["rai_policy_name"]

    print(f"🛡️ Defining and deploying RAI Policy: '{policy_name}'...")

    content_filters = []

    # Add Jailbreak Protection
    content_filters.append(
        RaiPolicyContentFilter(
            name="Jailbreak",
            source=RaiPolicyContentSource.PROMPT,
            blocking=config["guardrails"]["controls"]["jailbreak"]["action"] == "Block",
            enabled=config["guardrails"]["controls"]["jailbreak"]["enabled"],
        )
    )

    # Add Indirect Prompt Injection
    content_filters.append(
        RaiPolicyContentFilter(
            # name="Indirect Prompt Injection", # Not supported
            name="Indirect Attack",
            # name="Prompt Shield", # Not supported
            source=RaiPolicyContentSource.PROMPT,
            blocking=config["guardrails"]["controls"]["indirect_prompt_injections"][
                "action"
            ]
            == "Block",
            enabled=config["guardrails"]["controls"]["indirect_prompt_injections"][
                "enabled"
            ],
        ),
    )

    # Add Content Harms filters (Hate, Sexual, Self-Harm, Violence) based on the configuration
    content_filters.extend(
        [
            RaiPolicyContentFilter(
                name="Hate",
                source=RaiPolicyContentSource.PROMPT,
                severity_threshold={
                    "High": ContentLevel.LOW,
                    "Medium": ContentLevel.MEDIUM,
                    "Low": ContentLevel.HIGH,
                }.get(config["guardrails"]["controls"]["content_harms"]["hate"]),
                blocking=config["guardrails"]["controls"]["content_harms"]["action"]
                == "Block",
                enabled=config["guardrails"]["controls"]["content_harms"]["enabled"],
            ),
            RaiPolicyContentFilter(
                name="Hate",
                source=RaiPolicyContentSource.COMPLETION,
                severity_threshold={
                    "High": ContentLevel.LOW,
                    "Medium": ContentLevel.MEDIUM,
                    "Low": ContentLevel.HIGH,
                }.get(config["guardrails"]["controls"]["content_harms"]["hate"]),
                blocking=config["guardrails"]["controls"]["content_harms"]["action"]
                == "Block",
                enabled=config["guardrails"]["controls"]["content_harms"]["enabled"],
            ),
            RaiPolicyContentFilter(
                name="Sexual",
                source=RaiPolicyContentSource.PROMPT,
                severity_threshold={
                    "High": ContentLevel.LOW,
                    "Medium": ContentLevel.MEDIUM,
                    "Low": ContentLevel.HIGH,
                }.get(config["guardrails"]["controls"]["content_harms"]["sexual"]),
                blocking=config["guardrails"]["controls"]["content_harms"]["action"]
                == "Block",
                enabled=config["guardrails"]["controls"]["content_harms"]["enabled"],
            ),
            RaiPolicyContentFilter(
                name="Sexual",
                source=RaiPolicyContentSource.COMPLETION,
                severity_threshold={
                    "High": ContentLevel.LOW,
                    "Medium": ContentLevel.MEDIUM,
                    "Low": ContentLevel.HIGH,
                }.get(config["guardrails"]["controls"]["content_harms"]["sexual"]),
                blocking=config["guardrails"]["controls"]["content_harms"]["action"]
                == "Block",
                enabled=config["guardrails"]["controls"]["content_harms"]["enabled"],
            ),
            RaiPolicyContentFilter(
                name="Selfharm",
                source=RaiPolicyContentSource.PROMPT,
                severity_threshold={
                    "High": ContentLevel.LOW,
                    "Medium": ContentLevel.MEDIUM,
                    "Low": ContentLevel.HIGH,
                }.get(config["guardrails"]["controls"]["content_harms"]["self_harm"]),
                blocking=config["guardrails"]["controls"]["content_harms"]["action"]
                == "Block",
                enabled=config["guardrails"]["controls"]["content_harms"]["enabled"],
            ),
            RaiPolicyContentFilter(
                name="Selfharm",
                source=RaiPolicyContentSource.COMPLETION,
                severity_threshold={
                    "High": ContentLevel.LOW,
                    "Medium": ContentLevel.MEDIUM,
                    "Low": ContentLevel.HIGH,
                }.get(config["guardrails"]["controls"]["content_harms"]["self_harm"]),
                blocking=config["guardrails"]["controls"]["content_harms"]["action"]
                == "Block",
                enabled=config["guardrails"]["controls"]["content_harms"]["enabled"],
            ),
            RaiPolicyContentFilter(
                name="Violence",
                source=RaiPolicyContentSource.PROMPT,
                severity_threshold={
                    "High": ContentLevel.LOW,
                    "Medium": ContentLevel.MEDIUM,
                    "Low": ContentLevel.HIGH,
                }.get(config["guardrails"]["controls"]["content_harms"]["violence"]),
                blocking=config["guardrails"]["controls"]["content_harms"]["action"]
                == "Block",
                enabled=config["guardrails"]["controls"]["content_harms"]["enabled"],
            ),
            RaiPolicyContentFilter(
                name="Violence",
                source=RaiPolicyContentSource.COMPLETION,
                severity_threshold={
                    "High": ContentLevel.LOW,
                    "Medium": ContentLevel.MEDIUM,
                    "Low": ContentLevel.HIGH,
                }.get(config["guardrails"]["controls"]["content_harms"]["violence"]),
                blocking=config["guardrails"]["controls"]["content_harms"]["action"]
                == "Block",
                enabled=config["guardrails"]["controls"]["content_harms"]["enabled"],
            ),
        ]
    )

    # Add Profanity Filter (Prompt & Completion)
    content_filters.extend(
        [
            RaiPolicyContentFilter(
                name="Profanity",
                source=RaiPolicyContentSource.PROMPT,
                blocking=config["guardrails"]["controls"]["profanity"]["action"]
                == "Block",
                enabled=config["guardrails"]["controls"]["profanity"]["enabled"],
            ),
            RaiPolicyContentFilter(
                name="Profanity",
                source=RaiPolicyContentSource.COMPLETION,
                blocking=config["guardrails"]["controls"]["profanity"]["action"]
                == "Block",
                enabled=config["guardrails"]["controls"]["profanity"]["enabled"],
            ),
        ]
    )

    # Add protected material filters for both text and code
    content_filters.extend(
        [
            RaiPolicyContentFilter(
                name="Protected Material Text",
                source=RaiPolicyContentSource.PROMPT,
                blocking=config["guardrails"]["controls"]["protected_materials"][
                    "action"
                ]
                == "Block",
                enabled=config["guardrails"]["controls"]["protected_materials"]["text"],
            ),
            RaiPolicyContentFilter(
                name="Protected Material Text",
                source=RaiPolicyContentSource.COMPLETION,
                blocking=config["guardrails"]["controls"]["protected_materials"][
                    "action"
                ]
                == "Block",
                enabled=config["guardrails"]["controls"]["protected_materials"]["text"],
            ),
            RaiPolicyContentFilter(
                name="Protected Material Code",
                source=RaiPolicyContentSource.PROMPT,
                blocking=config["guardrails"]["controls"]["protected_materials"][
                    "action"
                ]
                == "Block",
                enabled=config["guardrails"]["controls"]["protected_materials"]["code"],
            ),
            RaiPolicyContentFilter(
                name="Protected Material Code",
                source=RaiPolicyContentSource.COMPLETION,
                blocking=config["guardrails"]["controls"]["protected_materials"][
                    "action"
                ]
                == "Block",
                enabled=config["guardrails"]["controls"]["protected_materials"]["code"],
            ),
        ]
    )

    # Create the RAI Policy object with the defined content filters
    rai_policy = RaiPolicy(
        properties=RaiPolicyProperties(
            mode=RaiPolicyMode.BLOCKING,
            base_policy_name="Microsoft.Default",
            content_filters=content_filters,
        )
    )

    with CognitiveServicesManagementClient(
        credential=credential, 
        subscription_id=subscription_id) as mgmt_client:

        # Deploy the policy resource via Azure Management REST endpoint
        deployed_policy = mgmt_client.rai_policies.create_or_update(
            resource_group_name=resource_group_name,
            account_name=account_name,
            rai_policy_name=policy_name,
            rai_policy=rai_policy,
        )

        print(
            f"✅ RAI Policy deployed successfully. Resource ID:\n   {deployed_policy.id}\n"
        )

    return deployed_policy.id


# ============================================
# Vector Store
# ============================================

def upload_and_build_vector_store(
        project_client: AIProjectClient,
        knowledge_base_folder: str
) -> object:
    with project_client.get_openai_client() as openai_client:
        # Upload files
        knowledge_base_path = Path(knowledge_base_folder)
        print(f"\nReading Knowledge Base folder: {knowledge_base_path.name}")

        uploaded_file_ids = []
        try:
            ALLOWED = {".txt", ".md", ".pdf", ".docx", ".pptx", ".html", ".json"}
            for path in knowledge_base_path.iterdir():
                if path.is_file() and path.suffix.lower() in ALLOWED and not path.name.startswith("."):
                    print(f"🔄 Uploading file: {path.name} {path.stat().st_size / 1024:.2f} KB ...")
                    with open(path, "rb") as file_stream:
                        uploaded_file = openai_client.files.create(
                            file=(path.name, file_stream), purpose="assistants"
                        )
                    
                    openai_client.files.wait_for_processing(uploaded_file.id)
                    uploaded_file_ids.append(uploaded_file.id)
                    print(f"✅ File uploaded (File ID: {uploaded_file.id}, Bytes: {uploaded_file.bytes})")

        except Exception as e:
            print(f"❌ Error occurred while uploading files: {e!s}")
            raise
        
        # Create Vector Store
        print("\n⚡️ Creating Vector Store for Knowledge Base...")
        try:
            vector_store_name = f"knowledge_base_{os.urandom(4).hex()}"
            vector_store = openai_client.vector_stores.create(name=vector_store_name)
            print(f"✅ Vector Store created (ID: {vector_store.id} Name: {vector_store_name})")
        except Exception as e:
            print(f"❌ Error occurred while creating Vector Store: {e!s}")
            raise

        # Attach Uploaded Files to Vector Store
        print("\n⚡️ Indexing files into Vector Store...")    
        attach_files(openai_client, vector_store.id, uploaded_file_ids)
        print("✅ Indexing completed successfully!")

    return vector_store


def attach_files(client, vector_store_id: str, file_ids: list[str]) -> None:
    failed = []
    for fid in file_ids:
        vs_file = client.vector_stores.files.create_and_poll(
            vector_store_id=vector_store_id, file_id=fid
        )
        if vs_file.status == "completed":
            print(f"Indexed {fid}")
        else:
            print(f"❗️ {fid}: {vs_file.status} {vs_file.last_error}")
            failed.append(fid)

    if failed:
        raise RuntimeError(f"{len(failed)} file(s) failed to index: {failed}")
    

# ============================================
# Agent Creation
# ============================================

def create_or_update_agent(
    project_client: AIProjectClient,
    config: dict,
    deployment_model_name: str,
    policy_arm_id: str,
    vector_store_id: str
) -> AgentVersionDetails:
    agent_name = config["agent_name"]
    system_prompt = config["system_prompt"]

    print(f"\n🔄 Processing agent: {agent_name}")
    rai_config = RaiConfig(rai_policy_name=policy_arm_id)

    try:
        # Initialize File Search Tool
        file_search_tool = FileSearchTool(vector_store_ids=[vector_store_id])

        print(f"🤖 Creating or updating agent: {agent_name}")
        agent = project_client.agents.create_version(
            agent_name=agent_name,
            definition=PromptAgentDefinition(
                model=deployment_model_name,
                instructions=system_prompt,
                rai_config=rai_config,
                tools=[file_search_tool]
            )
        )

        print(f"✅ Agent created or updated successfully (ID: {agent.id})")

        return agent
    except HttpResponseError as e:
        print(f"❌ Azure REST API Error: {e.message}")
        raise
    except Exception as e:
        print(f"❌ Unexpected error: {e!s}")
        raise


def main() -> int:
    print("🚀 Starting agent deployment to Microsoft Foundry...")
    print("=" * 60)
  
    try:
        credential = DefaultAzureCredential()
        policy_arm_id = create_or_update_rai_policy(
                        credential, 
                        subscription_id, 
                        resource_group_name, 
                        foundry_name,
                        config)
        with AIProjectClient(
            endpoint=project_endpoint, 
            credential=credential
            ) as project_client:
            
            print(f"🛜 Connected to Microsoft Foundry project at: {project_endpoint}")

            vector_store = upload_and_build_vector_store(
                project_client,
                knowledge_base_folder
            )

            agent = create_or_update_agent(
                project_client,
                config,
                deployment_model_name,
                policy_arm_id,
                vector_store.id
            )
            
            print("✅ Agent deployment completed successfully!")
            print(agent)
        
        return 0
    except Exception as e:  # noqa: BLE001
        print(f"❌ Deployment failed: {e!s}")
        return 1


if __name__=="__main__":
    sys.exit(main())
