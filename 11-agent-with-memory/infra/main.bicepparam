using './main.bicep'

// Common
param location = 'canadacentral'

// Resource Group
param rgName = 'ai-sandbox-rg'
param rgTags = {
  environment: 'sandbox'
}

// Foundry
var suffix = '01'
param aiFoundryName = 'kuvondik-practice-${suffix}'
param aiProjectName = '${aiFoundryName}-proj'
param aiFoundrySkuName = 'S0'
param aiFoundryIdentityType = 'SystemAssigned'
param aiProjectIdentityType = 'SystemAssigned'
param aiFoundryDisableLocalAuth = false

// Model Deployment
param llmModelName = 'gpt-5.4-mini'
param llmModelFormat = 'OpenAI'
param llmModelVersion = '2026-03-17'
param llmModelCapacity = 50
param embeddingModelName = 'text-embedding-3-small'
param embeddingModelFormat = 'OpenAI'
param embeddingModelVersion ='1'
param embeddingModelCapacity = 10

// Workspace
param logAnalyticsName = '${aiFoundryName}-law-tracing'
param logAnalyticsSkuName = 'PerGB2018'
param logAnalyticsRetentionInDays = 30

// Application Insights
param appInsightsName = '${aiFoundryName}-appi-tracing'
param appInsightsKind = 'web'
param appInsightsAppType = 'web'
param disablePublicIngestion = false
param disablePublicQuery = false

// Application Insights connection with Foundry account
param connectionCategory = 'AppInsights'
param connectionApiType = 'Azure'
