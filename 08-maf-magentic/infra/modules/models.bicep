param aiFoundryName string

param llmModelName string
param llmModelFormat string
param llmModelVersion string
param llmModelCapacity int

resource aiFoundry 'Microsoft.CognitiveServices/accounts@2026-09-01' existing = {
  name: aiFoundryName
}

resource llmModelDeployment 'Microsoft.CognitiveServices/accounts/deployments@2026-09-01' = {
  parent: aiFoundry
  name: llmModelName
  sku: {
    capacity: llmModelCapacity
    name: 'GlobalStandard'
  }
  properties: {
    model: {
      name: llmModelName
      format: llmModelFormat
      version: llmModelVersion
    }
  }
}

output llmModelName string = llmModelDeployment.name
