targetScope = 'subscription'

param location string
param rgName string
param rgTags object

param aiFoundryName string
param aiProjectName string

param aiFoundrySkuName string
param aiFoundryIdentityType string
param aiProjectIdentityType string
param aiFoundryDisableLocalAuth bool

param aiSearchName string
param aiSearchSkuName string
param aiSearchReplicaCount int
param aiSearchPartitionCount int
param aiSearchHostingMode string
param aiSearchDisableLocalAuth bool

param llmModelName string
param llmModelFormat string
param llmModelVersion string
param llmModelCapacity int

param embeddingModelName string
param embeddingModelFormat string
param embeddingModelVersion string
param embeddingModelCapacity int

resource rg 'Microsoft.Resources/resourceGroups@2025-04-01' = {
  name: rgName
  location: location
  tags: rgTags
}

module foundryDeployment 'modules/foundry.bicep' = {
  name: 'foundry_deployment-${aiFoundryName}'
  scope: rg
  params: {
    aiFoundryName: aiFoundryName
    aiProjectName: aiProjectName
    location: location
    aiFoundrySkuName: aiFoundrySkuName
    aiFoundryIdentityType: aiFoundryIdentityType
    aiProjectIdentityType: aiProjectIdentityType
    aiFoundryDisableLocalAuth: aiFoundryDisableLocalAuth
  }
}

module modelDeployment 'modules/models.bicep' = {
  name: 'model_deployment-${aiFoundryName}'
  scope: rg
  params: {
    aiFoundryName: foundryDeployment.outputs.foundryName

    // LLM
    llmModelName: llmModelName
    llmModelFormat: llmModelFormat
    llmModelVersion: llmModelVersion
    llmModelCapacity: llmModelCapacity

    // Embedding model
    embeddingModelName: embeddingModelName
    embeddingModelFormat: embeddingModelFormat
    embeddingModelVersion: embeddingModelVersion
    embeddingModelCapacity: embeddingModelCapacity
  }
}

output foundryName string = foundryDeployment.outputs.foundryName
output foundryProjectEndpoint string = foundryDeployment.outputs.foundryProjectEndpoint

module aiSearchDeployment 'modules/ai-search.bicep' = {
  name: 'ai_search_deployment'
  scope: rg
  params: {
    name: aiSearchName
    location: location
    skuName: aiSearchSkuName
    replicaCount: aiSearchReplicaCount
    partitionCount:aiSearchPartitionCount
    hostingMode: aiSearchHostingMode
    disableLocalAuth: aiSearchDisableLocalAuth
  }
}
