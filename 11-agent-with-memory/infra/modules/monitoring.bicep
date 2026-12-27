/*
Monitoring Module
---------------------------------------
This module creates workspace-based Application Insights for agent tracing with:
1. Log Analytics workspace
2. Application Insights component
3. Connection on the Foundry account so agents export OpenTelemetry traces here  
*/

param aiFoundryName string
param location string

// Workspace
param logAnalyticsName string
param logAnalyticsSkuName string
param logAnalyticsRetentionInDays int

// Application Insights component
param appInsightsName string
param appInsightsKind string
param appInsightsAppType string
param disablePublicIngestion bool
param disablePublicQuery bool

// Connection
param connectionCategory string
param connectionApiType string

resource aiFoundry 'Microsoft.CognitiveServices/accounts@2026-09-01' existing = {
  name: aiFoundryName
  scope: resourceGroup()
}

resource logAnalytics 'Microsoft.OperationalInsights/workspaces@2026-03-01' = {
  name: logAnalyticsName
  location: location
  properties:{
    sku: {
      name: logAnalyticsSkuName
    }
    retentionInDays: logAnalyticsRetentionInDays
  }
}

resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: appInsightsName
  location: location
  kind: appInsightsKind
  properties: {
    Application_Type: appInsightsAppType
    WorkspaceResourceId: logAnalytics.id
    publicNetworkAccessForIngestion: disablePublicIngestion ? 'Disabled' : 'Enabled'
    publicNetworkAccessForQuery: disablePublicQuery ? 'Disabled' : 'Enabled'
  }
}

resource connection 'Microsoft.CognitiveServices/accounts/connections@2026-09-01' = {
  name: '${aiFoundryName}-appinsights'
  parent: aiFoundry
  properties: {
    category: connectionCategory
    target: appInsights.id
    authType:'ApiKey'
    isSharedToAll: true
    credentials:{
      key: appInsights.properties.ConnectionString
    }
    metadata: {
      ApiType: connectionApiType
      ResourceId: appInsights.id
    }
  }
}

@description('Resource ID of the Application Insights component.')
output appInsightsId string = appInsights.id

@description('Application ID of the Application Insights component (for trace queries).')
output appInsightsAppId string = appInsights.properties.AppId

@description('Resource ID of the Log Analytics workspace backing Application Insights.')
output logAnalyticsId string = logAnalytics.id

@description('Name of the Log Analytics workspace.')
output logAnalyticsName string = logAnalytics.name

@description('Name of the Application Insights component.')
output appInsightsName string = appInsights.name
