# Requires an existing delegated Microsoft Graph PowerShell connection in the target tenant.
# Only creates dedicated objects. A state file records IDs for retry and rollback.
[CmdletBinding()]
param(
  [Parameter(Mandatory)][guid]$Tenant,
  [Parameter(Mandatory)][guid]$Pilot,
  [Parameter(Mandatory)][string]$SitesPath,
  [Parameter(Mandatory)][string]$StatePath,
  [ValidatePattern('^[a-zA-Z0-9 ._-]{3,52}$')][string]$Label='Authguidance pilot',
  [switch]$Apply
)
$ErrorActionPreference='Stop'
. "$PSScriptRoot/PairRules.ps1"
if ($Tenant -eq [guid]::Empty -or $Pilot -eq [guid]::Empty -or (Get-MgContext).TenantId -ne $Tenant){throw 'Tenant and pilot must be explicit and match the delegated tenant.'}
$graphId='00000003-0000-0000-c000-000000000000'
$sites=@(Get-Content -LiteralPath $SitesPath -Raw|ConvertFrom-Json -AsHashtable)
if (!(Test-ExactSet $sites.role @('guide','proof')) -or $sites[0].hostname -eq $sites[1].hostname -or $sites[0].principalId -eq $sites[1].principalId){throw 'Provide two distinct sites and managed identities from pilot.bicep.'}
foreach ($site in $sites) {
  if ($site.hostname -notmatch '^[a-z0-9-]+(\.[a-z0-9-]+)?\.azurewebsites\.net$' -or !($site.principalId -as [guid]) -or [guid]$site.principalId -eq [guid]::Empty) {throw 'Invalid hosting output.'}
}
if (Test-Path -LiteralPath $StatePath) {
  $m=Get-Content -LiteralPath $StatePath -Raw|ConvertFrom-Json -AsHashtable
  if ($m.tenant -ne $Tenant -or $m.pilot -ne $Pilot -or $m.label -ne $Label -or !($m.run -as [guid])){throw 'State does not match pilot.'}
} else {
  if (!$Apply) {throw 'No state file. Use -Apply to create dedicated pilot objects.'}
  $m=@{run=[guid]::NewGuid().ToString();tenant=$Tenant.ToString();pilot=$Pilot.ToString();label=$Label;guide=@{};proof=@{}}
}
function Save {
  $m|ConvertTo-Json -Depth 20|Set-Content -LiteralPath "$StatePath.tmp"
  if (!$IsWindows){chmod 600 "$StatePath.tmp"}
  Move-Item -LiteralPath "$StatePath.tmp" -Destination $StatePath -Force
}
function G([string]$path,$body=$null){
  $request=@{Method='GET';Uri="https://graph.microsoft.com/v1.0$path";OutputType='Json'}
  if($null -ne $body){
    if(!$Apply){throw "Missing configuration. Read-only review did not write to Entra."}
    $request.Method='POST';$request.Body=$body|ConvertTo-Json -Depth 25 -Compress;$request.ContentType='application/json'
  }
  $json=Invoke-MgGraphRequest @request
  $o=$json | ConvertFrom-Json -AsHashtable
  if($o['@odata.nextLink']){throw 'Incomplete response. Review stopped.'}
  return $o
}
$ms=G "/servicePrincipals(appId='$graphId')?`$select=id,oauth2PermissionScopes"
$scopeId=($ms.oauth2PermissionScopes | Where-Object value -ceq 'UserAuthenticationMethod.Read').id
if (!$scopeId){throw 'Missing delegated permission.'}
$base='/identity/conditionalAccess/policies'
$requested=Get-PairProfile
$m.verified=$false
Save
if ($m.profileDigest -and $m.profileDigest -ne $requested.digest) {throw 'Use a fresh isolated pair for a changed profile.'}
$m.profileDigest=$requested.digest
$m.target=$requested.profile.target
Save
if ($m.target -ceq 'securityKeys') {
  $strengthPath='/identity/conditionalAccess/authenticationStrength/policies'
  $strengthName="$Label - FIDO2 models"
  $marker="Dedicated key profile $($m.run)"
  if (!$m.customStrength) {
    $old=G $strengthPath
    if ($old.value | Where-Object displayName -eq $strengthName){throw 'Strength name collision'}
    $m.customStrength=(G $strengthPath @{displayName=$strengthName;description=$marker;allowedCombinations=@('fido2')}).id
    Save
  }
  $cfgPath="$strengthPath/$($m.customStrength)"
  $strength=G $cfgPath
  if ($strength.description -ne $marker -or $strength.policyType -ne 'custom') {throw 'Unexpected strength'}
  $cfg=G "$cfgPath/combinationConfigurations"
  if (!$cfg.value.Count -and !$m.proof.policy) {
    $null=G "$cfgPath/combinationConfigurations" (Get-KeyRestriction $requested.profile)
  }
}
Assert-Profile $m
foreach ($site in $sites) {
  $stage=$site.role
  $a=$m[$stage]
  $display="$Label - $stage"
  $policyName="$display - "+ $(if($stage -eq 'guide'){'MFA'}elseif($m.target -eq 'securityKeys'){'Approved FIDO2 models'}else{'Phishing-resistant MFA'})
  $origin="https://$($site.hostname)"
  $uris=@("$origin/signin-oidc","$origin/signout-callback-oidc")
  $desc="Dedicated two-app pilot $($m.run)"
  $access=@()
  if($stage -eq 'guide'){$access+=@{resourceAppId=$graphId;resourceAccess=@(@{id=$scopeId;type='Scope'})}}
  if(!$a.app){
    if ((G "/applications?`$filter=displayName eq '$display'&`$select=id").value.Count){throw "Name collision for $display"}
    $r=G '/applications' @{displayName=$display;description=$desc;signInAudience='AzureADMyOrg';isFallbackPublicClient=$false;web=@{redirectUris=$uris};requiredResourceAccess=$access}
    $a.client=$r.appId;$a.app=$r.id;$a.hostname=$site.hostname;$a.identity=$site.principalId
    Save
    Start-Sleep 3
  }
  $reg=G "/applications/$($a.app)"
  if($reg.description -ne $desc -or $reg.appId -ne $a.client -or $reg.signInAudience -ne 'AzureADMyOrg' -or
     !(Test-ExactSet $reg.web.redirectUris $uris) -or $reg.passwordCredentials.Count -or $reg.keyCredentials.Count -or
     $reg.publicClient.redirectUris.Count -or $reg.spa.redirectUris.Count -or $reg.isFallbackPublicClient -or
     $reg.web.implicitGrantSettings.enableAccessTokenIssuance -or $reg.web.implicitGrantSettings.enableIdTokenIssuance -or
     $a.identity -ne $site.principalId -or $a.hostname -ne $site.hostname){throw "Registration mismatch for $stage"}
  $api=$reg.requiredResourceAccess
  if(($stage -eq 'proof' -and $api.Count) -or ($stage -eq 'guide' -and ($api.Count -ne 1 -or $api[0].resourceAppId -ne $graphId -or $api[0].resourceAccess.Count -ne 1 -or $api[0].resourceAccess[0].type -ne 'Scope' -or $api[0].resourceAccess[0].id -ne $scopeId))){throw "Unexpected API declaration for $stage"}
  if(!$a.sp){
    $s=G '/servicePrincipals' @{appId=$a.client;appRoleAssignmentRequired=$true}
    $a.sp=$s.id;Save;Start-Sleep 3
  }
  $sp="/servicePrincipals/$($a.sp)"
  $enterprise=G $sp
  if($enterprise.appId -ne $a.client -or !$enterprise.appRoleAssignmentRequired -or !$enterprise.accountEnabled -or (G "$sp/appRoleAssignments").value.Count){throw "Unexpected enterprise app access for $stage"}
  $issuer="https://login.microsoftonline.com/$Tenant/v2.0"
  $aud='api://AzureADTokenExchange'
  $trustPath="/applications/$($a.app)/federatedIdentityCredentials"
  if(!$a.trust){
    $a.trust=(G $trustPath @{name='pilot-host';issuer=$issuer;subject=$site.principalId;audiences=@($aud)}).id;Save
  }
  $p=G $trustPath
  if($p.value.Count -ne 1 -or $p.value[0].id -ne $a.trust -or $p.value[0].issuer -cne $issuer -or $p.value[0].subject -cne $site.principalId -or !(Test-ExactSet $p.value[0].audiences @($aud))){throw "Trust mismatch for $stage"}
  if(!$a.policy) {
    if ((G "${base}?`$filter=displayName eq '$policyName'").value.Count) {throw "Policy name already exists."}
    $definition=@{
      displayName=$policyName;state='enabled'
      conditions=@{applications=@{includeApplications=@($a.client)};users=@{includeUsers=@($Pilot.ToString())};clientAppTypes=@('all')}
      grantControls=@{operator='OR';authenticationStrength=@{id=Get-PilotStrength $stage $m}}
    }
    $a.policy=(G $base $definition).id;Save
  }
  $ca=G "$base/$($a.policy)"
  if (!(Test-PilotPolicy $ca $stage $a.client $Pilot.ToString() $m)){throw "Policy mismatch for $stage"}
  $scopes=Get-PilotScopes $stage
  if(!$a.grant){
    $a.grant=(G '/oauth2PermissionGrants' @{consentType='Principal';principalId=$Pilot.ToString();clientId=$a.sp;resourceId=$ms.id;scope=$scopes}).id;Save
  }
  if(!$a.assignment){
    $a.assignment=(G "$sp/appRoleAssignedTo" @{principalId=$Pilot.ToString();appRoleId=[guid]::Empty.ToString();resourceId=$a.sp}).id;Save;Start-Sleep 3
  }
  $grants=(G "$sp/oauth2PermissionGrants").value
  $assigned=(G "$sp/appRoleAssignedTo").value
  if($grants.Count -ne 1 -or $grants[0].consentType -ne 'Principal' -or $grants[0].resourceId -ne $ms.id -or $grants[0].principalId -ne $Pilot -or !(Test-ExactSet ($grants[0].scope.Trim() -split ' +') ($scopes -split ' '))){throw "Consent mismatch for $stage"}
  if($assigned.Count -ne 1 -or $assigned[0].principalId -ne $Pilot){throw "Assignment mismatch for $stage"}
  Write-Output "$display verified"
}
if ($m.guide.client -eq $m.proof.client -or $m.guide.policy -eq $m.proof.policy){throw 'Expected a separate policy and app ID per stage.'}
$m.verified=$true
$m.verifiedUtc=[DateTimeOffset]::UtcNow.ToString('o')
Save
