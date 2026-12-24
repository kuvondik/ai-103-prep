param aiFoundryName string
param aiProjectName string
param location string

param aiFoundrySkuName string
param aiFoundryIdentityType string
param aiProjectIdentityType string
param aiFoundryDisableLocalAuth bool

resource aiFoundry 'Microsoft.CognitiveServices/accounts@2026-09-01' = {
  name: aiFoundryName
  location: location
  identity: {
    type: aiFoundryIdentityType
  }
  sku: {
    name: aiFoundrySkuName
  }
  kind: 'AIServices'
  properties:{
    allowProjectManagement: true
    customSubDomainName: aiFoundryName
    disableLocalAuth: aiFoundryDisableLocalAuth
  }
}

resource aiProject 'Microsoft.CognitiveServices/accounts/projects@2026-09-01' = {
  parent: aiFoundry
  name: aiProjectName
  location: location
  identity:{
    type: aiProjectIdentityType
  }
  properties: {}
}

output foundryName string = aiFoundry.name
output foundryProjectName string = aiProject.name
output foundryProjectEndpoint string = 'https://${aiFoundry.properties.customSubDomainName}.services.ai.azure.com/api/projects/${aiProject.name}'
output foundryProjectPrincipalId string = aiProject.identity.principalId
output foundryProjectId string = aiProject.id
