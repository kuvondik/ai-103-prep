# ai-103-prep

Hands-on Microsoft Foundry practice projects, built step by step: from a first model call to an agentic RAG chatbot.

| # | Project | What it covers |
|---|---------|----------------|
| 01 | [microsoft-foundry-intro](01-microsoft-foundry-intro) | Deploy Foundry + a model with Bicep, chat with it from Python |
| 02 | [bicep](02-bicep) | Bicep templates: standard, debugging and improved versions |
| 03 | [agent-intro](03-agent-intro) | Create a Foundry prompt agent and chat with it |
| 04 | [agent-guardrails](04-agent-guardrails) | Same agent, plus a custom guardrail (RAI) policy |
| 05 | [agentic-rag](05-agentic-rag) | Agent with File Search over your own documents, deployed via a Deployment Stack |

## Prerequisites

- Azure subscription and [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) (`az login`)
- Python 3.14+ (3.15 for projects 01 and 05) and [uv](https://docs.astral.sh/uv/)

## Before you start

- Each project has its own `README.md` with run steps. Do them in order, as later projects build on earlier ones.
- The scripts use the placeholder names `kuvondik-practice` (Foundry resource), `ai-sandbox-rg` (resource group) and `canadacentral` (region). Foundry resource names are globally unique, so change them to your own.
- Copy `.env.example` to `.env` in each project and fill it in. `.env` is git-ignored; never commit it.
- Projects 03, 04 and 05 reuse the same resource group, Foundry name and agent name. Run each project's cleanup step before starting the next one.
- Resources cost money. Run the project's cleanup step when you finish.
