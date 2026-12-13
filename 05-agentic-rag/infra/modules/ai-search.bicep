param name string
param location string
param skuName string
param replicaCount int
param partitionCount int
param hostingMode string
param disableLocalAuth bool

resource aiSearch 'Microsoft.Search/searchServices@2026-11-01' = {
  name: name
  location: location
  sku: {
    name: skuName
  }
  properties: {
    replicaCount: replicaCount
    partitionCount: partitionCount
    hostingMode: hostingMode
    disableLocalAuth: disableLocalAuth
  }
}

output aiSearchName string = aiSearch.name
output aiSearchEndpoint string = 'https://${aiSearch.name}.search.windows.net'
