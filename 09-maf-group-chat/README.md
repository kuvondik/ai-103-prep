# 09 - Multi-Agent Group Chat Workflow (Microsoft Agent Framework)

A writer and a critic, two Foundry prompt agents, share one conversation through the [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/) `GroupChatBuilder`. You ask for a short explanation, the writer drafts it and the critic reviews the draft.

| Agent | Job |
|-------|-----|
| `writer-agent` | Drafts a short explanation, and revises it when given feedback |
| `critic-agent` | Reviews accuracy, clarity and length, and gives at most 3 fixes or replies `APPROVED` |

Unlike [08 - maf-magentic](../08-maf-magentic), there is no manager agent: the code picks the next speaker. `app.py` sets:

- **Speaker order** (`selection_func`): round robin, so writer then critic.
- **Stop rule** (`termination_condition`): the chat ends once it holds 3 messages, which are your request, the draft and the review.
- **Output** (`intermediate_output_from`): the replies of both agents are printed, not only a final message.

The project:

- deploys Foundry, a chat model, a Log Analytics workspace and Application Insights (connected to the Foundry account for agent tracing) as an Azure Deployment Stack (`infra/main.bicep`, parameters in `infra/main.bicepparam`);
- grants the Foundry project's managed identity read access to the traces: Log Analytics Reader on the workspace and Monitoring Reader on Application Insights (`infra/modules/monitoring-access.bicep`);
- creates the two agents from `configs/config.yaml` (`infra/agent_deployment.py`), and can delete them again (`infra/agent_deletion.py`);
- runs the group chat in a console app (`app.py`) and reports how long the run took.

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
4. Create or update the two agents:
   ```bash
   python infra/agent_deployment.py
   ```
   A newly created Foundry project can answer `Project not found` for a while. The script retries, up to 6 attempts with a growing delay.
5. Run the app and type one request, for example `Explain Azure RBAC in under 100 words`:
   ```bash
   python app.py
   ```

Agent instructions are in `configs/config.yaml`. Traces from the agents are sent to the Application Insights resource that the deployment connects to the Foundry account.

## Current limitations

- **No revision round.** The chat stops after the critic's review, so the writer never applies the feedback, and an `APPROVED` reply does not change anything.
- **One request per launch.** The app reuses the same workflow, which still holds the first conversation. A second message runs no agents and only prints `The group chat has reached its termination condition.` Type `quit` and start the app again for a new request.

## Clean up

To delete only the agents and keep the Azure resources:

```bash
python infra/agent_deletion.py
```

To delete everything (the stack, the soft-deleted Log Analytics workspace and the Foundry account):

```bash
bash scripts/3-cleanup.sh
```
