az group delete --name ai-sandbox-rg --yes

az cognitiveservices account list-deleted --output table

az cognitiveservices account purge \
--location canadacentral \
--resource-group ai-sandbox-rg \
--name kuvondik-practice-01