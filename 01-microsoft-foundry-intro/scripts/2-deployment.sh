az group create \
--name ai-sandbox-rg \
--location canadacentral

az deployment group create \
--resource-group ai-sandbox-rg \
--template-file resource_deployment.bicep \
--parameters aiFoundryName=kuvondik-practice-01

az deployment group show \
--resource-group ai-sandbox-rg \
--name resource_deployment \
--query properties.outputs