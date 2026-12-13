param aiFoundryName string

// LLM
param llmModelName string
param llmModelFormat string
param llmModelVersion string
param llmModelCapacity int

// Embedding model
param embeddingModelName string
param embeddingModelFormat string
param embeddingModelVersion string
param embeddingModelCapacity int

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

resource embeddingModelDeployment 'Microsoft.CognitiveServices/accounts/deployments@2026-09-01' = {
  dependsOn: [llmModelDeployment]
  parent: aiFoundry
  name: embeddingModelName
  sku: {
    capacity: embeddingModelCapacity
    name: 'GlobalStandard'
  }
  properties: {
    model: {
      name: embeddingModelName
      format: embeddingModelFormat
      version: embeddingModelVersion
    }
  }
}

output llmModelName string = llmModelDeployment.name
output embeddingModelName string = embeddingModelDeployment.name
