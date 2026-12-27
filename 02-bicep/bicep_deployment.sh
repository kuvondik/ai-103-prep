# Create a resource group
az group create -n ai-sandbox-rg -l canadacentral

# Optional: build an ARM template from bicep file
az bicep build --file 01-standard.bicep

# Create resources by running a bicep file
az deployment group create \
-g ai-sandbox-rg \
--template-file 01-standard.bicep \
--parameters aiFoundryName=kuvondik-practice-01

# Display deployment outputs
az deployment group show \
-g ai-sandbox-rg \
-n 01-standard \
--query properties.outputs

# Clean up (run only when you are finished with the resources)
# Delete resources
az group delete -n ai-sandbox-rg --yes

az cognitiveservices account list-deleted -o table

az cognitiveservices account purge \
-l canadacentral \
-g ai-sandbox-rg \
-n kuvondik-practice-01