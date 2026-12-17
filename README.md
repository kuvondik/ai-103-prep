# ai-103-prep

Hands-on Microsoft Foundry practice projects, built step by step: from a first model call to an agentic RAG chatbot and a multi-agent pipeline.

| # | Project | What it covers |
|---|---------|----------------|
| 01 | [microsoft-foundry-intro](01-microsoft-foundry-intro) | Deploy Foundry + a model with Bicep, chat with it from Python |
| 02 | [bicep](02-bicep) | Bicep templates: standard, debugging and improved versions |
| 03 | [agent-intro](03-agent-intro) | Create a Foundry prompt agent and chat with it |
| 04 | [agent-guardrails](04-agent-guardrails) | Same agent, plus a custom guardrail (RAI) policy |
| 05 | [agentic-rag](05-agentic-rag) | Agent with File Search over your own documents, deployed via a Deployment Stack |
| 06 | [maf-sequential](06-maf-sequential) | Four-agent sequential pipeline (Microsoft Agent Framework) that turns a topic into a reviewed quiz, with Application Insights tracing |

## Prerequisites

- Azure subscription and [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) (`az login`)
- Python 3.14+ (3.15 for projects 01, 05 and 06) and [uv](https://docs.astral.sh/uv/)

## Before you start

- Each project has its own `README.md` with run steps. Do them in order, as later projects build on earlier ones. Run every command from inside the project's folder.
- The scripts use the placeholder names `kuvondik-practice` (Foundry resource), `ai-sandbox-rg` (resource group) and `canadacentral` (region). Foundry resource names are globally unique, so change them to your own. In projects 05 and 06 the names appear both in `infra/main.bicepparam` and in the scripts, so change both.
- Copy `.env.example` to `.env` in each project and fill it in. `.env` is git-ignored; never commit it.
- Projects 03 to 06 reuse the same resource group, Foundry name and (in 03 to 05) agent name. Run each project's cleanup step before starting the next one.
- Resources cost money. Run the project's cleanup step when you finish.
