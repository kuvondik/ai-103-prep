# 10 - Agent Tool Calling (Code Interpreter)

A Foundry prompt agent that can run code. `python-agent` is a Python expert with the Code Interpreter tool: it writes code, runs it in a sandbox, fixes it if the run fails, and reports what the interpreter actually returned. You chat with it in the console.

The project:

- deploys Foundry, a chat model, a Log Analytics workspace and Application Insights (connected to the Foundry account for agent tracing) as an Azure Deployment Stack (`infra/main.bicep`, parameters in `infra/main.bicepparam`);
- grants the Foundry project's managed identity read access to the traces: Log Analytics Reader on the workspace and Monitoring Reader on Application Insights (`infra/modules/monitoring-access.bicep`);
- creates the agent with the Code Interpreter tool from `config.yaml` (`infra/agent_deployment.py`), and can delete it again (`infra/agent_deletion.py`);
- starts a console chat with the agent (`app.py`).

Unlike projects 06 to 09, there is no Microsoft Agent Framework here. `app.py` calls the agent directly through the Responses API of the project's OpenAI client, as a pinned agent version. It keeps one conversation for the whole session, so follow-up questions see earlier turns, and it prints the reply as it streams. It prints only the agent's text, not the code the interpreter ran.

The agent's instructions in `config.yaml` tell it to:

- help only with Python, and say so briefly for anything else;
- run code before presenting it as working, and test normal input and edge cases;
- skip running for purely conceptual questions;
- fix and rerun failed code, and mark code that cannot run in the sandbox (network access, credentials, missing packages, your files) as untested;
- never invent output.

## Run

The deployment creates role assignments, so your account needs permission to do that on the subscription (for example Owner, or Contributor plus User Access Administrator).

Run every command from this folder (`config.yaml` is read by a relative path).

1. Sign in and install dependencies (Python 3.15, see `.python-version`):
   ```bash
   az login
   bash scripts/1-env_setup.sh    # uv sync, create .env
   source .venv/bin/activate
   ```
2. Edit `infra/main.bicepparam` (Foundry name and suffix, region, model) and the matching names in `scripts/2-deployment.sh` and `scripts/3-cleanup.sh`, then deploy the stack (the script runs a what-if first and continues without pausing):
   ```bash
   bash scripts/2-deployment.sh
   ```
3. Fill in `.env`:
   - `PROJECT_ENDPOINT`: stack output `foundryProjectEndpoint` (`https://<foundry-name>.services.ai.azure.com/api/projects/<foundry-name>-proj`)
   - `DEPLOYMENT_MODEL_NAME`: `llmModelName` from `infra/main.bicepparam`
   - `AGENT_NAME`: `python-agent`, the `name` in `config.yaml`
4. Create the agent:
   ```bash
   python infra/agent_deployment.py
   ```
   A newly created Foundry project can answer `Project not found` for a while. The script retries, up to 6 attempts with a growing delay.
5. Set `AGENT_VERSION` in `.env` to the version of the agent that step 4 created. Every run of step 4 creates a new version, so update it after each run, or the app keeps talking to the old one.
6. Chat (type `quit` to exit), for example `Write a function that merges two sorted lists and test it`:
   ```bash
   python app.py
   ```

Traces from the agent are sent to the Application Insights resource that the deployment connects to the Foundry account.

## Clean up

To delete only the agent and keep the Azure resources:

```bash
python infra/agent_deletion.py
```

To delete everything (the stack, the soft-deleted Log Analytics workspace and the Foundry account):

```bash
bash scripts/3-cleanup.sh
```
