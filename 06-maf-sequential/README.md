# 06 - Multi-Agent Sequential Pipeline (Microsoft Agent Framework)

A study-quiz generator made of four Foundry prompt agents that run one after another with the [Microsoft Agent Framework](https://learn.microsoft.com/agent-framework/) `SequentialBuilder`. You give it a topic and it prints a reviewed multiple-choice quiz with an answer key.

| Stage | Agent | Job |
|-------|-------|-----|
| 1 | `planner-agent` | Breaks the topic into 3-5 subtopics (JSON) |
| 2 | `explainer-agent` | Writes beginner study notes for each subtopic |
| 3 | `quiz-maker-agent` | Writes 5 multiple-choice questions from the notes (JSON) |
| 4 | `reviewer-agent` | Checks the quiz against the notes, fixes problems, returns the final quiz (JSON) |

The project:

- deploys Foundry, a chat model, a Log Analytics workspace and Application Insights (connected to the Foundry account for agent tracing) as an Azure Deployment Stack (`infra/main.bicep`, parameters in `infra/main.bicepparam`);
- creates the four agents from `configs/config.yaml` (`infra/agent_deployment.py`);
- runs the pipeline in a console app (`app.py`), then parses the final JSON, checks its structure (5 questions, 4 options, answer A-D) and prints it.

Agent names live in `configs/names.py` and must match the `name` fields in `configs/config.yaml`.

## Run

Run every command from this folder (`configs` is installed into the virtual environment, and `configs/config.yaml` is read by a relative path).

1. Sign in and install dependencies (Python 3.15, see `.python-version`):
   ```bash
   az login
   bash scripts/1-env_setup.sh    # uv sync, create .env
   source .venv/bin/activate
   ```
2. Edit `infra/main.bicepparam` (Foundry name, region, model) and the matching names in `scripts/2-deployment.sh` and `scripts/3-cleanup.sh`, then preview and deploy the stack:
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
5. Generate a quiz (type a topic, or `quit` to exit):
   ```bash
   python app.py
   ```

Agent instructions are in `configs/config.yaml`. Traces from the agents are sent to the Application Insights resource that the deployment connects to the Foundry account.

## Clean up

```bash
bash scripts/3-cleanup.sh
```