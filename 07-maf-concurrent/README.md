# 07 - Multi-Agent Concurrent Workflow (Microsoft Agent Framework)

An exam-preparation helper made of three Foundry prompt agents that run in parallel with the [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/) `ConcurrentBuilder`. You give it an exam topic and it prints a summary, a set of flashcards and a list of common mistakes.

| Agent | Job |
|-------|-----|
| `summary-agent` | Writes a 5-7 bullet summary of the key concepts |
| `flashcard-agent` | Creates 8 question-and-answer flashcards |
| `exam-traps-agent` | Lists 5 common mistakes or confusing points, with the correct idea for each |

All three receive the same topic and cannot see each other's work. In [06 - maf-sequential](../06-maf-sequential), by contrast, each agent builds on the previous agent's output.

The project:

- deploys Foundry, a chat model, a Log Analytics workspace and Application Insights (connected to the Foundry account for agent tracing) as an Azure Deployment Stack (`infra/main.bicep`, parameters in `infra/main.bicepparam`);
- grants the Foundry project's managed identity read access to the traces: Log Analytics Reader on the workspace and Monitoring Reader on Application Insights (`infra/modules/monitoring-access.bicep`);
- creates the three agents from `configs/config.yaml` (`infra/agent_deployment.py`), and can delete them again (`infra/agent_deletion.py`);
- runs the workflow in a console app (`app.py`), prints each agent's section and reports how long the run took.

Agent names live in `configs/names.py` and must match the `name` fields in `configs/config.yaml`.

## Run

The deployment creates role assignments, so your account needs permission to do that on the subscription (for example Owner, or Contributor plus User Access Administrator).

Run every command from this folder (`configs` is installed into the virtual environment, and `configs/config.yaml` is read by a relative path).

1. Sign in and install dependencies (Python 3.15, see `.python-version`):
   ```bash
   az login
   bash scripts/1-env_setup.sh    # uv sync, create .env
   source .venv/bin/activate
   ```
2. Edit `infra/main.bicepparam` (Foundry name, region, model) and the matching names in `scripts/2-deployment.sh` and `scripts/3-cleanup.sh`, then deploy the stack (the script runs a what-if first and continues without pausing):
   ```bash
   bash scripts/2-deployment.sh
   ```
3. Fill in `.env`:
   - `PROJECT_ENDPOINT`: stack output `foundryProjectEndpoint` (`https://<foundry-name>.services.ai.azure.com/api/projects/<foundry-name>-proj`)
   - `DEPLOYMENT_MODEL_NAME`: `llmModelName` from `infra/main.bicepparam`
4. Create or update the three agents:
   ```bash
   python infra/agent_deployment.py
   ```
5. Run the app (type a topic, or `quit` to exit):
   ```bash
   python app.py
   ```

Agent instructions are in `configs/config.yaml`. Traces from the agents are sent to the Application Insights resource that the deployment connects to the Foundry account.

## Clean up

To delete only the agents and keep the Azure resources:

```bash
python infra/agent_deletion.py
```

To delete everything (the stack, the soft-deleted Log Analytics workspace and the Foundry account):

```bash
bash scripts/3-cleanup.sh
```
