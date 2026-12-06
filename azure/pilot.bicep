targetScope = 'resourceGroup'

@description('Globally available prefix for two new sites. The second uses the suffix -proof.')
@minLength(2)
@maxLength(44)
param prefix string
param location string = resourceGroup().location
param guideClientId string = ''
param proofClientId string = ''
@description('Object ID of the single assigned pilot user in this tenant.')
param pilotObjectId string = ''
@description('Enable only after both application assignments, federation, consent and CA policies are verified.')
param live bool = false
param profileDigest string = ''

var siteNames = [prefix, '${prefix}-proof']
var roles = ['guide', 'proof']
var clients = [guideClientId, proofClientId]
var ready = live && length(profileDigest) == 64 && !empty(pilotObjectId) && !empty(guideClientId) && !empty(proofClientId) && toLower(guideClientId) != toLower(proofClientId)

resource plan 'Microsoft.Web/serverfarms@2024-11-01' = {
  name: '${prefix}-f1'
  location: location
  kind: 'linux'
  sku: { name: 'F1', tier: 'Free' }
  properties: { reserved: true }
}
resource ids 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = [for name in siteNames: {
  name: '${name}-identity'
  location: location
}]
resource sites 'Microsoft.Web/sites@2024-11-01' = [for (name, i) in siteNames: {
  name: name
  location: location
  kind: 'app,linux'
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: { '${ids[i].id}': {} }
  }
  properties: {
    serverFarmId: plan.id
    httpsOnly: true
    clientAffinityEnabled: false
    siteConfig: {
      linuxFxVersion: 'DOTNETCORE|10.0'
      appCommandLine: 'dotnet /home/site/wwwroot/AuthGuidance.dll'
      alwaysOn: false
      ftpsState: 'Disabled'
      minTlsVersion: '1.2'
      scmMinTlsVersion: '1.2'
      http20Enabled: true
    }
  }
}]
resource settings 'Microsoft.Web/sites/config@2024-11-01' = [for (name, i) in siteNames: {
  parent: sites[i]
  name: 'appsettings'
  properties: {
    AllowedHosts: sites[i].properties.defaultHostName
    AzureAd__TenantId: tenant().tenantId
    AzureAd__ClientId: clients[i]
    AzureAd__ClientCredentials__0__SourceType: 'SignedAssertionFromManagedIdentity'
    AzureAd__ClientCredentials__0__ManagedIdentityClientId: ids[i].properties.clientId
    Guidance__Live: string(ready)
    Guidance__ProfileDigest: profileDigest
    Guidance__Role: roles[i]
    Guidance__PilotObjectId: pilotObjectId
    Guidance__ReadMethods: string(i == 0)
    Guidance__PeerOrigin: 'https://${sites[1-i].properties.defaultHostName}'
    Guidance__AppServiceOrigin: 'https://${sites[i].properties.defaultHostName}'
    Guidance__SiteRoot: '/home/site/wwwroot/public'
    SCM_DO_BUILD_DURING_DEPLOYMENT: 'false'
  }
}]
resource denyScm 'Microsoft.Web/sites/basicPublishingCredentialsPolicies@2024-11-01' = [for (name, i) in siteNames: {
  parent: sites[i]
  name: 'scm'
  properties: { allow: false }
}]
resource denyFtp 'Microsoft.Web/sites/basicPublishingCredentialsPolicies@2024-11-01' = [for (name, i) in siteNames: {
  parent: sites[i]
  name: 'ftp'
  properties: { allow: false }
}]
output applications array = [for (name, i) in siteNames: {
  role: roles[i]
  name: name
  hostname: sites[i].properties.defaultHostName
  principalId: ids[i].properties.principalId
}]
