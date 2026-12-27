# Log Analytics will be soft-deleted if the stack is deleted.
# So redeployment with the same name could fail.
# Therefore, force delete it before stack deletion. 
az monitor log-analytics workspace delete \
  --resource-group ai-sandbox-rg \
  --workspace-name kuvondik-practice-01-law-tracing \
  --force \
  --yes

# Delete stack
az stack sub delete \
  --name kuvondik-practice-stack \
  --action-on-unmanage deleteAll \
  --yes

# Review
az group exists -n ai-sandbox-rg
az stack sub list -o table
az cognitiveservices account list-deleted -o table

# Purge foundry account
az cognitiveservices account purge \
  --name kuvondik-practice-01 \
  --resource-group ai-sandbox-rg \
  --location canadacentral