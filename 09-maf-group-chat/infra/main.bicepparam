using './main.bicep'

// Common params
param location = 'canadacentral'

// Resource Group params
param rgName = 'ai-sandbox-rg'
param rgTags = {
  environment: 'sandbox'
}

// Foundry params
var suffix = '01'
param aiFoundryName = 'kuvondik-practice-${suffix}'
param aiProjectName = '${aiFoundryName}-proj'
param aiFoundrySkuName = 'S0'
param aiFoundryIdentityType = 'SystemAssigned'
param aiProjectIdentityType = 'SystemAssigned'
param aiFoundryDisableLocalAuth = false

// Model Deployment params
param llmModelName = 'gpt-5.4-mini'
param llmModelFormat = 'OpenAI'
param llmModelVersion = '2026-03-17'
param llmModelCapacity = 50

// Workspace params
param logAnalyticsName = '${aiFoundryName}-law-tracing'
param logAnalyticsSkuName = 'PerGB2018'
param logAnalyticsRetentionInDays = 30

// Application Insights params
param appInsightsName = '${aiFoundryName}-appi-tracing'
param appInsightsKind = 'web'
param appInsightsAppType = 'web'
param disablePublicIngestion = false
param disablePublicQuery = false

// Application Insights connection with Foundry account params
param connectionCategory = 'AppInsights'
param connectionApiType = 'Azure'
