# Delete resources
az group delete -n ai-sandbox-rg --yes

az cognitiveservices account list-deleted -o table

az cognitiveservices account purge \
-l canadacentral \
-g ai-sandbox-rg \
-n kuvondik-practice-01