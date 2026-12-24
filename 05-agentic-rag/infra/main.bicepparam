using './main.bicep'

param location = 'canadacentral'
param rgName = 'ai-sandbox-rg'
param rgTags = {
  environment: 'sandbox'
}

var suffix = '01'
param aiFoundryName = 'kuvondik-practice-${suffix}'
param aiProjectName = '${aiFoundryName}-proj'
param aiFoundrySkuName = 'S0'
param aiFoundryIdentityType = 'SystemAssigned'
param aiProjectIdentityType = 'SystemAssigned'
param aiFoundryDisableLocalAuth = false

param aiSearchName = '${aiFoundryName}-aisearch'
param aiSearchSkuName = 'basic'
param aiSearchReplicaCount = 1
param aiSearchPartitionCount = 1
param aiSearchHostingMode = 'Default'
param aiSearchDisableLocalAuth = true

param llmModelName = 'gpt-5.4-mini'
param llmModelFormat = 'OpenAI'
param llmModelVersion = '2026-03-17'
param llmModelCapacity = 50

param embeddingModelName = 'text-embedding-3-small'
param embeddingModelFormat = 'OpenAI'
param embeddingModelVersion ='1'
param embeddingModelCapacity = 10
