# 08 - Multi-Agent Magentic Workflow (Microsoft Agent Framework)

An exam study coach made of four Foundry prompt agents, orchestrated with the [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/) `MagenticBuilder`. A manager agent plans the task, decides which specialist acts next, checks the progress and writes the final answer. Unlike the fixed order of [06 - maf-sequential](../06-maf-sequential) or the fan-out of [07 - maf-concurrent](../07-maf-concurrent), the route is decided while the workflow runs.

| Agent | Role | Job |
|-------|------|-----|
| `manager-agent` | Manager | Plans, assigns steps to the specialists, checks results and combines them into the final answer |
| `tutor-agent` | Participant | Explains one exam topic with an example and a common mistake |
| `quiz-agent` | Participant | Writes 5 multiple-choice questions with short explanations |
| `grader-agent` | Participant | Checks answers against a quiz, reports the score and names the weakest subtopic |

The workflow stops after at most 10 rounds (`max_round_count`), and replans if it stalls for too long (`max_stall_count=3`). Both are set in `app.py`.

The project:

- deploys Foundry, a chat model, a Log Analytics workspace and Application Insights (connected to the Foundry account for agent tracing) as an Azure Deployment Stack (`infra/main.bicep`, parameters in `infra/main.bicepparam`);
- grants the Foundry project's managed identity read access to the traces: Log Analytics Reader on the workspace and Monitoring Reader on Application Insights (`infra/modules/monitoring-access.bicep`);
- creates the four agents from `configs/config.yaml` (`infra/agent_deployment.py`), and can delete them again (`infra/agent_deletion.py`);
- runs the workflow in a console app (`app.py`), prints the final answer and reports how long the run took.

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
4. Create or update the four agents:
   ```bash
   python infra/agent_deployment.py
   ```
5. Run the app and type one request, for example `Teach me Azure RBAC and then give me a quiz`:
   ```bash
   python app.py
   ```

**Current limitation:** the app answers only one request per launch. A Magentic workflow cannot be run again after it has answered, and `app.py` reuses the same one, so a second message prints an error. Type `quit` and start the app again for a new request. This also means you cannot answer a quiz in a follow-up message.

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
