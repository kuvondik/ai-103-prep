# 1.Create a resource group
az group create -n ai-sandbox-rg -l canadacentral

# Optional: build an ARM template from bicep file
# az bicep build --file infra/resource-deployment.bicep

# 2.Create resources by running a bicep file
az deployment group create \
-g ai-sandbox-rg \
--template-file infra/resource-deployment.bicep \
--parameters aiFoundryName=kuvondik-practice-01

# 3.Display deployment outputs
az deployment group show \
-g ai-sandbox-rg \
-n resource-deployment \
--query properties.outputs
