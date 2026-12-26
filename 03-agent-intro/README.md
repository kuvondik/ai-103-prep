# 03 - Agent Intro

Deploys Foundry with Bicep, creates a prompt agent from `config.yaml` (name and system prompt), and chats with it in the console.

## Run

1. Sign in and install dependencies (Python 3.15, see `.python-version`):

   ```bash
   az login
   bash scripts/1-env_setup.sh    # uv sync, create .env
   source .venv/bin/activate
   ```

2. Deploy the Foundry resources (edit names in the script first):

   ```bash
   bash scripts/2-deployment.sh
   ```

3. Fill in `.env`:
   - `PROJECT_ENDPOINT`: deployment output `project_endpoint`
   - `DEPLOYMENT_MODEL_NAME`: deployment output `model_deployment_name`
   - `AGENT_NAME`: same as `agent_name` in `config.yaml`
4. Create or update the agent:

   ```bash
   python infra/agent_deployment.py
   ```

5. Chat with it (type `quit` to exit):

   ```bash
   python src/agent_execution.py
   ```

## Clean up

```bash
bash scripts/3-cleanup.sh
```
