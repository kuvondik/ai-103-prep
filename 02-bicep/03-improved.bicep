// https://github.com/microsoft-foundry/foundry-samples/blob/main/infrastructure/infrastructure-setup-bicep/00-basic/main.bicep

/*
==========================
  General params
==========================
*/
param suffix string = '01'
param aiFoundryName string = 'kuvondik-practice-${suffix}'
param aiProjectName string = '${aiFoundryName}-proj'

@allowed([
  'canadacentral'
])

param location string = any(resourceGroup().location)

/*
==================================
  AI Foundry / Cognitive Services
==================================
*/
param accountSkuName string = 'S0'
param accountIdentityType string = 'SystemAssigned'
param accountKind string = 'AIServices'
param disableLocalAuth bool = false

/*
==================================
  Model Deployment
==================================
*/
param modelName string = 'gpt-5.4-nano'
param modelFormat string = 'OpenAI'
param modelVersion string = '2026-03-17'

/*
  An AI Foundry resource is a variant of a CognitiveServices/account resource type
*/
resource aiFoundry 'Microsoft.CognitiveServices/accounts@2026-09-01' = {
  name: aiFoundryName
  location: location
  identity: {
    type: accountIdentityType
  }
  sku: {
    name: accountSkuName 
  }
  kind: accountKind
  properties: {
    // required to work in AI Foundry
    allowProjectManagement: true

    // Defines developer API endpoint subdomain
    customSubDomainName: aiFoundryName

    disableLocalAuth: disableLocalAuth
  }
}


/*
Developer APIs are exposed via a project, which groups in and outputs that relate to one use case, including files.
It is advisable to create project right away, so development teams can directly get started.
Projects may be granted individual RBAC permission and identities on top of what account provides.
*/
resource aiProject 'Microsoft.CognitiveServices/accounts/projects@2026-09-01' = {
  name: aiProjectName
  parent: aiFoundry
  location: location
  identity: {
    type: 'SystemAssigned'
  }
  properties: {}
}

/*
  Optionally deploy a model to use in playground, agents and other tools.
*/
resource modelDeployment 'Microsoft.CognitiveServices/accounts/deployments@2026-09-01' = {
  name: modelName
  parent: aiFoundry
  sku: {
    capacity: 50 // kTPM
    name: 'GlobalStandard'
  }
  properties: {
    model: {
      name: modelName
      format: modelFormat
      version: modelVersion
    }
  }
}
/*
  OUTPUT
*/
output openai_endpoint string = 'https://${aiFoundry.properties.customSubDomainName}.services.ai.azure.com/openai/v1'
output model_deployment_name string = modelDeployment.name
output ai_foundry_name string = aiFoundry.name
output ai_project_name string = aiProject.name
