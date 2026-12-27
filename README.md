# ai-103-prep

Hands-on Microsoft Foundry practice projects, built step by step: from a first model call to an agentic RAG chatbot, multi-agent workflows, tool calling and agent memory.

| # | Project | What it covers |
| --- | --------- | ---------------- |
| 01 | [microsoft-foundry-intro](01-microsoft-foundry-intro) | Deploy Foundry + a model with Bicep, chat with it from Python |
| 02 | [bicep](02-bicep) | Bicep templates: standard, debugging and improved versions |
| 03 | [agent-intro](03-agent-intro) | Create a Foundry prompt agent and chat with it |
| 04 | [agent-guardrails](04-agent-guardrails) | Same agent, plus a custom guardrail (RAI) policy |
| 05 | [agentic-rag](05-agentic-rag) | Agent with File Search over your own documents, deployed via a Deployment Stack |
| 06 | [maf-sequential](06-maf-sequential) | Four-agent sequential pipeline (Microsoft Agent Framework) that turns a topic into a reviewed quiz, with Application Insights tracing |
| 07 | [maf-concurrent](07-maf-concurrent) | Three agents running in parallel (Microsoft Agent Framework) that turn an exam topic into a summary, flashcards and common mistakes |
| 08 | [maf-magentic](08-maf-magentic) | Study coach where a manager agent directs tutor, quiz and grader agents (Microsoft Agent Framework Magentic orchestration) |
| 09 | [maf-group-chat](09-maf-group-chat) | Writer and critic agents taking turns in one conversation (Microsoft Agent Framework group chat) |
| 10 | [agent-tool-calling](10-agent-tool-calling) | Python expert agent with the Code Interpreter tool, called through the Responses API |
| 11 | [agent-with-memory](11-agent-with-memory) | Agent with the Memory Search tool, which remembers user preferences across conversations |

## Prerequisites

- Azure subscription and [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) (`az login`)
- Python 3.15+ and [uv](https://docs.astral.sh/uv/)

## Before you start

- Each project has its own `README.md` with run steps. Do them in order, as later projects build on earlier ones. Run every command from inside the project's folder.
- The scripts use the placeholder names `kuvondik-practice-01` (Foundry resource), `ai-sandbox-rg` (resource group) and `canadacentral` (region). Foundry resource names are globally unique, so change them to your own. In projects 05 to 11 the names appear both in `infra/main.bicepparam` and in the scripts, so change both.
- Copy `.env.example` to `.env` in each project and fill it in. `.env` is git-ignored; never commit it.
- Projects 03 to 11 reuse the same resource group, Foundry name and (in 03 to 05) agent name. Run each project's cleanup step before starting the next one.
- Resources cost money. Run the project's cleanup step when you finish.
