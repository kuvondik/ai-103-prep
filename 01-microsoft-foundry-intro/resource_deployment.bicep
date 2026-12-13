param aiFoundryName string
param aiProjectName string = '${aiFoundryName}-proj'
param llmModelDeploymentName string = '${aiFoundryName}-llm-deploy'
param location string = resourceGroup().location

// Foundry Resource
resource aiFoundry 'Microsoft.CognitiveServices/accounts@2026-09-01' = {
  name: aiFoundryName
  location: location
  identity: {
    type:'SystemAssigned'
  }
  sku: {
      name: 'S0'
  }
  kind: 'AIServices'
  properties: {
    allowProjectManagement: true
    customSubDomainName: aiFoundryName
    disableLocalAuth: false
  }
}

// Foundry Project
resource aiFoundryProject 'Microsoft.CognitiveServices/accounts/projects@2026-09-01' = {
  name: aiProjectName
  parent: aiFoundry
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {}
}

// LLM Model Deployment
resource llmModelDeployment 'Microsoft.CognitiveServices/accounts/deployments@2026-09-01' = {
  name: llmModelDeploymentName
  parent: aiFoundry
  sku: {
    capacity: 50 // kTPM
    name: 'GlobalStandard'
  }
  properties: {
    model: {
      name: 'gpt-5.4-nano'
      format: 'OpenAI'
      version: '2026-03-17'
    }
  }
}

// Output
output openai_endpoint string = 'https://${aiFoundry.properties.customSubDomainName}.services.ai.azure.com/openai/v1'
output llm_model_deployment_name string = llmModelDeployment.name
