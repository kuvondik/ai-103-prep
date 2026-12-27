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

param llmModelName string
param llmModelFormat string
param llmModelVersion string
param llmModelCapacity int

param embeddingModelName string
param embeddingModelFormat string
param embeddingModelVersion string
param embeddingModelCapacity int

param logAnalyticsName string
param logAnalyticsSkuName string
param logAnalyticsRetentionInDays int

param appInsightsName string
param appInsightsKind string
param appInsightsAppType string
param disablePublicIngestion bool
param disablePublicQuery bool

param connectionCategory string
param connectionApiType string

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

    llmModelName: llmModelName
    llmModelFormat: llmModelFormat
    llmModelVersion: llmModelVersion
    llmModelCapacity: llmModelCapacity
    
    embeddingModelName: embeddingModelName
    embeddingModelFormat: embeddingModelFormat
    embeddingModelVersion: embeddingModelVersion
    embeddingModelCapacity: embeddingModelCapacity
  }
}

module monitoringDeployment 'modules/monitoring.bicep' = {
  name: 'appinsights_deployment-${aiFoundryName}'
  scope: rg
  params: {
    location: location
    aiFoundryName: foundryDeployment.outputs.foundryName
    logAnalyticsName: logAnalyticsName
    logAnalyticsSkuName: logAnalyticsSkuName
    logAnalyticsRetentionInDays: logAnalyticsRetentionInDays
    appInsightsName: appInsightsName
    appInsightsKind: appInsightsKind
    appInsightsAppType: appInsightsAppType
    disablePublicIngestion: disablePublicIngestion
    disablePublicQuery: disablePublicQuery
    connectionCategory: connectionCategory
    connectionApiType: connectionApiType
  }
}

module monitoringAccess 'modules/monitoring-access.bicep' = {
  name: 'monitoring-access'
  scope: rg
  params:{
    logAnalyticsName: monitoringDeployment.outputs.logAnalyticsName
    appInsightsName:  monitoringDeployment.outputs.appInsightsName
    foundryProjectId: foundryDeployment.outputs.foundryProjectId
    foundryProjectPrincipalId: foundryDeployment.outputs.foundryProjectPrincipalId
  }
}

output foundryName string = foundryDeployment.outputs.foundryName
output foundryProjectEndpoint string = foundryDeployment.outputs.foundryProjectEndpoint
output logAnalyticsId string = monitoringDeployment.outputs.logAnalyticsId
output appInsightsName string = monitoringDeployment.outputs.appInsightsName
output appInsightsId string = monitoringDeployment.outputs.appInsightsId
output appInsightsAppId string = monitoringDeployment.outputs.appInsightsAppId
