# 05 - Agentic RAG

An agent that answers from your own documents. The project:

- deploys Foundry, a chat model, an embedding model and Azure AI Search as an Azure Deployment Stack (`infra/main.bicep`, parameters in `infra/main.bicepparam`);
- uploads the files in `knowledge-base/` to a vector store;
- creates an agent with the File Search tool and a guardrail (RAI) policy;
- starts a console chat with the agent (`app.py`).

## Run

1. Sign in and install dependencies (Python 3.15, see `.python-version`):
   ```bash
   az login
   bash scripts/env_setup.sh    # uv sync, create .env
   source .venv/bin/activate
   ```
2. Edit `infra/main.bicepparam` (Foundry name, region, models), then preview and deploy the stack:
   ```bash
   bash scripts/deployment.sh
   ```
3. Fill in `.env`:
   - `FOUNDRY_NAME`: `aiFoundryName` from `infra/main.bicepparam`
   - `PROJECT_ENDPOINT`: stack output `foundryProjectEndpoint` (`https://<foundry-name>.services.ai.azure.com/api/projects/<foundry-name>-proj`)
   - `DEPLOYMENT_MODEL_NAME`: `llmModelName` from `infra/main.bicepparam`
   - `AGENT_NAME` and `RAI_POLICY_NAME`: same as `agent_name` and `guardrails.rai_policy_name` in `config.yml`
   - `AZURE_SUBSCRIPTION_ID` (`az account show --query id -o tsv`) and `AZURE_RESOURCE_GROUP` (`rgName` from `infra/main.bicepparam`)
   - `KNOWLEDGE_BASE_FOLDER`: `knowledge-base`
4. Add your documents (`.pdf`, `.md`, `.txt`, `.docx`, ...) to `knowledge-base/`, then index them and create the agent:
   ```bash
   python infra/agent_deployment.py
   ```
5. Chat (type `quit` to exit):
   ```bash
   python app.py
   ```

Agent name, system prompt and guardrail settings are in `config.yml`.

## Clean up

```bash
bash scripts/cleanup.sh
```
