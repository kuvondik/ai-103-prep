# Delete
az stack sub delete \
  --name kuvondik-practice-stack \
  --action-on-unmanage deleteAll \
  --yes

az group exists -n ai-sandbox-rg
az stack sub list -o table

az cognitiveservices account list-deleted -o table
az cognitiveservices account purge \
  --name kuvondik-practice-01 \
  --resource-group ai-sandbox-rg \
  --location canadacentral