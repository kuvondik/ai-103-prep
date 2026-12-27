# 11 - Agent with Memory

A Foundry prompt agent with long-term memory. `agent-with-memory` uses the Memory Search tool (preview) to remember things about you, such as preferences, and use them in later conversations. You chat with it in the console.

The project:

- deploys Foundry, a chat model, an embedding model, a Log Analytics workspace and Application Insights (connected to the Foundry account for agent tracing) as an Azure Deployment Stack (`infra/main.bicep`, parameters in `infra/main.bicepparam`);
- grants the Foundry project's managed identity read access to the traces: Log Analytics Reader on the workspace and Monitoring Reader on Application Insights (`infra/modules/monitoring-access.bicep`);
- creates a memory store if it does not exist yet, then creates the agent from `config.yaml` with the Memory Search tool (`infra/agent_deployment.py`);
- can delete the agent again (`infra/agent_deletion.py`);
- starts a console chat with the agent (`app.py`).

As in [10 - agent-tool-calling](../10-agent-tool-calling), `app.py` calls a pinned agent version through the Responses API and streams the reply.

## How memory works here

| | Conversation history | Long-term memory |
|---|----------------------|------------------|
| Lasts | One run of `app.py` | Across runs |
| Kept in | A new conversation created at startup | The memory store (`MEMORY_STORE_NAME`) |

The memory store uses the chat model and the embedding model to process what it saves. The tool's scope is `{{$userId}}`, so memories are kept separately for each signed-in user. Memories are not written immediately: the tool waits until the conversation has been inactive, 300 seconds by default (`update_delay`), which this project does not change.

## Run

The deployment creates role assignments, so your account needs permission to do that on the subscription (for example Owner, or Contributor plus User Access Administrator).

Run every command from this folder (`config.yaml` is read by a relative path).

1. Sign in and install dependencies (Python 3.15, see `.python-version`):
   ```bash
   az login
   bash scripts/1-env_setup.sh    # uv sync, create .env
   source .venv/bin/activate
   ```
2. Edit `infra/main.bicepparam` (Foundry name and suffix, region, models) and the matching names in `scripts/2-deployment.sh` and `scripts/3-cleanup.sh`, then deploy the stack (the script runs a what-if first and continues without pausing):
   ```bash
   bash scripts/2-deployment.sh
   ```
3. Give the project's managed identity access to the models, which the memory store needs. The Bicep does not do this. The role ID below is Azure AI User (renamed Foundry User):
   ```bash
   PRINCIPAL_ID=$(az cognitiveservices account project show \
     --name <foundry-name> --project-name <foundry-name>-proj \
     --resource-group ai-sandbox-rg --query identity.principalId -o tsv)

   az role assignment create \
     --assignee-object-id "$PRINCIPAL_ID" \
     --assignee-principal-type ServicePrincipal \
     --role 53ca6127-db72-4b80-b1b0-d745d6d5456d \
     --scope $(az cognitiveservices account show --name <foundry-name> --resource-group ai-sandbox-rg --query id -o tsv)
   ```
4. Fill in `.env`:
   - `PROJECT_ENDPOINT`: stack output `foundryProjectEndpoint` (`https://<foundry-name>.services.ai.azure.com/api/projects/<foundry-name>-proj`)
   - `LLM_MODEL_DEPLOYMENT_NAME`: `llmModelName` from `infra/main.bicepparam`
   - `EMBEDDING_MODEL_DEPLOYMENT_NAME`: `embeddingModelName` from `infra/main.bicepparam`
   - `AGENT_NAME`: `agent-with-memory`, the `name` in `config.yaml`
   - `MEMORY_STORE_NAME`: a name of your choice, for example `BasicMemoryStore`
5. Create the memory store and the agent:
   ```bash
   python infra/agent_deployment.py
   ```
   A newly created Foundry project can answer `Project not found` for a while. Agent creation retries, up to 6 attempts with a growing delay; the memory store step does not, so run the script again if it fails there. An existing memory store is reused as it is.
6. Set `AGENT_VERSION` in `.env` to the version of the agent that step 5 created. Every run of step 5 creates a new version, so update it after each run, or the app keeps talking to the old one.
7. Chat (type `quit` to exit):
   ```bash
   python app.py
   ```

To see memory at work:

1. Tell the agent something about yourself, for example `I prefer answers with Python examples`.
2. Type `quit`, and wait more than 5 minutes.
3. Start `python app.py` again and ask `What do you know about my preferences?`

The agent's instructions are in `config.yaml`, and limit replies to 100 words.

## Clean up

To delete only the agent and keep the Azure resources and the memory store:

```bash
python infra/agent_deletion.py
```

To delete everything (the stack, the soft-deleted Log Analytics workspace and the Foundry account):

```bash
bash scripts/3-cleanup.sh
```
