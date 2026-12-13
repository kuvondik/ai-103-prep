param aiFoundryName string
param aiProjectName string = '${aiFoundryName}-proj'
param location string = resourceGroup().location

param accountSkuName string = 'S0'
param accountIdentityType string = 'SystemAssigned'
param accountKind string = 'AIServices'
param disableLocalAuth bool = false

param modelName string = 'gpt-5.4-nano'
param modelFormat string = 'OpenAI'
param modelVersion string = '2026-03-17'
param modelCapacity int = 50

resource aiFoundry 'Microsoft.CognitiveServices/accounts@2026-09-01' = {
  name: aiFoundryName
  location: location
  identity: {
    type: accountIdentityType
  }
  sku: {
    name: accountSkuName 
  }
  kind: accountKind
  properties: {
    // required to work in AI Foundry
    allowProjectManagement: true

    // Defines developer API endpoint subdomain
    customSubDomainName: aiFoundryName

    disableLocalAuth: disableLocalAuth
  }
}

resource aiProject 'Microsoft.CognitiveServices/accounts/projects@2026-09-01' = {
  name: aiProjectName
  parent: aiFoundry
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {}
}

resource modelDeployment 'Microsoft.CognitiveServices/accounts/deployments@2026-09-01' = {
  name: modelName
  parent: aiFoundry
  sku: {
    capacity: modelCapacity
    name: 'GlobalStandard'
  }
  properties: {
    model: {
      name: modelName
      format: modelFormat
      version: modelVersion
    }
  }
}

output openai_endpoint string = 'https://${aiFoundry.properties.customSubDomainName}.services.ai.azure.com/openai/v1'
output model_deployment_name string = modelDeployment.name
output project_endpoint string = 'https://${aiFoundry.properties.customSubDomainName}.services.ai.azure.com/api/projects/${aiProject.name}'
output ai_foundry_name string = aiFoundry.name
output ai_project_name string = aiProject.name
