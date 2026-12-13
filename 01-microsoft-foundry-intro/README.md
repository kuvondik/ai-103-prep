# 01 - Microsoft Foundry Intro

Deploys a Microsoft Foundry resource with a model using Bicep, then runs a streaming console chat against it using the Responses API and Entra ID authentication (no API keys).

## Run

1. Sign in and install dependencies (Python 3.15, see `.python-version`):
   ```bash
   az login
   bash scripts/00_environment_setup.sh    # uv sync, create .env
   source .venv/bin/activate
   ```
2. Deploy the resources (edit names in the script first):
   ```bash
   bash scripts/01_resource_deployment.sh
   ```
3. Configure the app. Set the following in `.env` (created by the setup script, or copy it from `.env.example`): `OPENAI_ENDPOINT` (deployment output `openai_endpoint`) and `MODEL_DEPLOYMENT_NAME` (deployment output `llm_model_deployment_name`, i.e. `<foundry-name>-llm-deploy`).
4. Chat (type `quit` to exit):
   ```bash
   python llm_execution.py
   ```

The system prompt is set in `config.yml`.

## Clean up

```bash
bash scripts/02_resource_deletion.sh
```
