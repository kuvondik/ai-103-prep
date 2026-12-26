# 04 - Agent Guardrails

Builds on project 03. Creates a custom guardrail (RAI) policy from the `guardrails` section of `config.yaml` (jailbreak, indirect prompt injection, content harms, profanity, protected materials), attaches it to the agent, and chats with it.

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
   - `FOUNDRY_NAME`: deployment output `ai_foundry_name`
   - `PROJECT_ENDPOINT`: deployment output `project_endpoint`
   - `DEPLOYMENT_MODEL_NAME`: deployment output `model_deployment_name`
   - `AGENT_NAME` and `RAI_POLICY_NAME`: same as `agent_name` and `guardrails.rai_policy_name` in `config.yaml`
   - `AZURE_SUBSCRIPTION_ID` (`az account show --query id -o tsv`) and `AZURE_RESOURCE_GROUP` (`ai-sandbox-rg`)
4. Create the guardrail policy and the agent:
   ```bash
   python infra/agent_deployment.py
   ```
5. Chat with it (type `quit` to exit). Try a jailbreak prompt to see the guardrail block it:
   ```bash
   python src/agent_execution.py
   ```

## Clean up

```bash
bash scripts/3-cleanup.sh
```
