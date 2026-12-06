targetScope = 'resourceGroup'

@description('Name of the existing App Service in this resource group.')
param appName string

@description('Name for the Front Door profile.')
param profileName string

@description('Globally available Front Door endpoint name.')
param endpointName string

@description('Public DNS subdomain used by browsers, such as auth.example.org.')
param publicHost string

@allowed([
  'Standard_AzureFrontDoor'
  'Premium_AzureFrontDoor'
])
param sku string = 'Standard_AzureFrontDoor'

@description('For Premium, set to a supported Front Door Private Link region near the app.')
param privateLinkRegion string = resourceGroup().location

@description('Enable after validating domain ownership. Keeps the default endpoint unlinked.')
param attachRoute bool = false

resource app 'Microsoft.Web/sites@2023-12-01' existing = {
  name: appName
}

resource profile 'Microsoft.Cdn/profiles@2024-09-01' = {
  name: profileName
  location: 'global'
  sku: { name: sku }
  properties: { originResponseTimeoutSeconds: 60 }
}

resource endpoint 'Microsoft.Cdn/profiles/afdEndpoints@2024-09-01' = {
  parent: profile
  name: endpointName
  location: 'global'
  properties: { enabledState: 'Enabled' }
}

resource domain 'Microsoft.Cdn/profiles/customDomains@2024-09-01' = {
  parent: profile
  name: 'guidance-domain'
  properties: {
    hostName: publicHost
    tlsSettings: {
      certificateType: 'ManagedCertificate'
      minimumTlsVersion: 'TLS12'
    }
  }
}

resource originGroup 'Microsoft.Cdn/profiles/originGroups@2024-09-01' = {
  parent: profile
  name: 'guidance'
  properties: {
    loadBalancingSettings: {
      sampleSize: 4
      successfulSamplesRequired: 3
      additionalLatencyInMilliseconds: 50
    }
    healthProbeSettings: {
      probePath: '/api/config'
      probeRequestType: 'GET'
      probeProtocol: 'Https'
      probeIntervalInSeconds: 120
    }
  }
}

resource origin 'Microsoft.Cdn/profiles/originGroups/origins@2024-09-01' = {
  parent: originGroup
  name: 'app-service'
  properties: union({
    hostName: app.properties.defaultHostName
    originHostHeader: app.properties.defaultHostName
    enforceCertificateNameCheck: true
    enabledState: 'Enabled'
    httpPort: 80
    httpsPort: 443
    priority: 1
    weight: 1000
  }, sku == 'Premium_AzureFrontDoor' ? {
    sharedPrivateLinkResource: {
      privateLink: { id: app.id }
      privateLinkLocation: privateLinkRegion
      groupId: 'sites'
      requestMessage: 'Connect the Authguidance edge profile to its web app.'
    }
  } : {})
}

resource route 'Microsoft.Cdn/profiles/afdEndpoints/routes@2024-09-01' = if (attachRoute) {
  parent: endpoint
  name: 'guidance'
  properties: {
    customDomains: [{ id: domain.id }]
    originGroup: { id: originGroup.id }
    patternsToMatch: ['/*']
    supportedProtocols: ['Http', 'Https']
    forwardingProtocol: 'HttpsOnly'
    httpsRedirect: 'Enabled'
    linkToDefaultDomain: 'Disabled'
    enabledState: 'Enabled'
    // Leaving cacheConfiguration absent disables shared caching for this route.
  }
  dependsOn: [origin]
}

output profileId string = profile.properties.frontDoorId
output dnsTarget string = endpoint.properties.hostName
