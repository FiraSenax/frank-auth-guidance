targetScope = 'resourceGroup'

@description('Globally available App Service name, using 2–50 lowercase letters, numbers and hyphens.')
@minLength(2)
@maxLength(50)
param appName string

@description('Application (client) ID of a single-tenant web app registration in this subscription’s tenant.')
@minLength(36)
@maxLength(36)
param appClientId string

param location string = resourceGroup().location

@description('Optional public hostname after its HTTPS binding is ready. Omit the scheme and path.')
param publicHost string = ''

@description('Front Door profile GUID (frontDoorId) for a public origin restricted to this profile.')
param frontDoorProfileId string = ''

@description('Disable the public ingress only after validating the approved Premium Private Link connection and private deployment access.')
param disablePublicOrigin bool = false

@description('Optional static public publisher CIDR for the SCM endpoint, such as a self-hosted build runner egress address with /32.')
param publishRunnerCidr string = ''

@description('Set only after verifying that enabled Conditional Access requires phishing-resistant MFA for every eligible user of this context.')
param phishingResistantContext string = ''

@description('Optional HTTPS page where a user can request enrollment after a confirmed session.')
param activationUrl string = ''

resource identity 'Microsoft.ManagedIdentity/userAssignedIdentities@2023-01-31' = {
  name: '${appName}-identity'
  location: location
}

resource plan 'Microsoft.Web/serverfarms@2023-12-01' = {
  name: '${appName}-plan'
  location: location
  kind: 'linux'
  sku: {
    name: 'B1'
    tier: 'Basic'
    capacity: 1
  }
  properties: {
    reserved: true
  }
}

resource app 'Microsoft.Web/sites@2023-12-01' = {
  name: appName
  location: location
  kind: 'app,linux'
  identity: {
    type: 'UserAssigned'
    userAssignedIdentities: {
      '${identity.id}': {}
    }
  }
  properties: {
    serverFarmId: plan.id
    httpsOnly: true
    publicNetworkAccess: disablePublicOrigin ? 'Disabled' : 'Enabled' 
    siteConfig: {
      linuxFxVersion: 'DOTNETCORE|10.0'
      appCommandLine: 'dotnet /home/site/wwwroot/AuthGuidance.dll'
      alwaysOn: true
      ftpsState: 'Disabled'
      minTlsVersion: '1.2'
      scmMinTlsVersion: '1.2'
      http20Enabled: true
      ipSecurityRestrictionsDefaultAction: empty(frontDoorProfileId) ? 'Allow' : 'Deny'
      ipSecurityRestrictions: empty(frontDoorProfileId) ? [] : [
        {
          name: 'Selected Front Door'
          priority: 100
          action: 'Allow'
          tag: 'ServiceTag'
          ipAddress: 'AzureFrontDoor.Backend'
          headers: {
            'x-azure-fdid': [frontDoorProfileId]
          }
        }
      ]
      scmIpSecurityRestrictionsUseMain: false
      scmIpSecurityRestrictionsDefaultAction: empty(publishRunnerCidr) ? 'Allow' : 'Deny'
      scmIpSecurityRestrictions: empty(publishRunnerCidr) ? [] : [
        {
          name: 'Publishing runner'
          priority: 100
          action: 'Allow'
          ipAddress: publishRunnerCidr
        }
      ]
    }
  }
}

resource settings 'Microsoft.Web/sites/config@2023-12-01' = {
  parent: app
  name: 'appsettings'
  properties: {
    AllowedHosts: empty(publicHost) ? app.properties.defaultHostName : '${app.properties.defaultHostName};${publicHost}'
    AzureAd__TenantId: tenant().tenantId
    AzureAd__ClientId: appClientId
    AzureAd__ClientCredentials__0__SourceType: 'SignedAssertionFromManagedIdentity'
    AzureAd__ClientCredentials__0__ManagedIdentityClientId: identity.properties.clientId
    Guidance__Live: 'true'
    Guidance__ActivationUrl: activationUrl
    Guidance__PhishingResistantContext: phishingResistantContext
    Guidance__AppServiceOrigin: 'https://${empty(publicHost) ? app.properties.defaultHostName : publicHost}'
    Guidance__SiteRoot: '/home/site/wwwroot/public'
    SCM_DO_BUILD_DURING_DEPLOYMENT: 'false'
  }
}

resource denyScmPassword 'Microsoft.Web/sites/basicPublishingCredentialsPolicies@2023-12-01' = {
  parent: app
  name: 'scm'
  properties: { allow: false }
}

resource denyFtpPassword 'Microsoft.Web/sites/basicPublishingCredentialsPolicies@2023-12-01' = {
  parent: app
  name: 'ftp'
  properties: { allow: false }
}

output hostname string = app.properties.defaultHostName
output identityName string = identity.name
output identityPrincipalId string = identity.properties.principalId
