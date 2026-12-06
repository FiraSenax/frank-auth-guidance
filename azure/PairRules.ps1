# Shared by the provisioning and read-only review scripts. Inputs are Graph JSON hashtables.
function Get-PilotStrength([string]$Stage,$Map=$null) {
  if ($Stage -eq 'proof' -and $Map.target -ceq 'securityKeys') {
    if (!($Map.customStrength -as [guid]) -or [guid]$Map.customStrength -eq [guid]::Empty) {throw 'Missing custom strength.'}
    return $Map.customStrength
  }
  switch($Stage) {
    guide { '00000000-0000-0000-0000-000000000002' }
    proof { '00000000-0000-0000-0000-000000000004' }
    default { throw 'Unknown stage' }
  }
}
function Get-PilotScopes([string]$Stage) {
  switch($Stage) {
    guide { 'openid profile offline_access UserAuthenticationMethod.Read' }
    proof { 'openid profile' }
    default { throw 'Unknown stage' }
  }
}
function Test-ExactSet($actual,$expected) {
  if($null -eq $actual -or $null -eq $expected) {return $false}
  $a=@($actual|Sort-Object -CaseSensitive)
  $b=@($expected|Sort-Object -CaseSensitive)
  if($a.Count -ne $b.Count){return $false}
  for($i=0;$i -lt $a.Count;$i++){if($a[$i] -cne $b[$i]){return $false}}
  return $true
}
function Test-OnlyProperties($obj,[string[]]$allowed) {
  if ($obj -isnot [System.Collections.IDictionary]) {return $false}
  foreach($k in $obj.Keys) {
    if ($k -in $allowed -or $k -match '^@odata\.' -or $k -match '@odata\.context$') {continue}
    $value=$obj[$k]
    if ($null -ne $value -and !($value -is [array] -and $value.Count -eq 0)) {return $false}
  }
  return $true
}
function Test-PilotPolicy($p,[string]$Stage,[string]$Client,[string]$User,$Map=$null) {
  if (!($Client -as [guid]) -or !($User -as [guid]) -or [guid]$Client -eq [guid]::Empty -or [guid]$User -eq [guid]::Empty){return $false}
  $c=$p.conditions
  $g=$p.grantControls
  return ($p.state -ceq 'enabled' -and
    (Test-ExactSet $c.applications.includeApplications @($Client)) -and
    (Test-ExactSet $c.users.includeUsers @($User)) -and
    (Test-ExactSet $c.clientAppTypes @('all')) -and
    (Test-OnlyProperties $c @('applications','users','clientAppTypes')) -and
    (Test-OnlyProperties $c.applications @('includeApplications')) -and
    (Test-OnlyProperties $c.users @('includeUsers')) -and
    $g.authenticationStrength.id -eq (Get-PilotStrength $Stage $Map) -and
    (Test-OnlyProperties $g @('operator','authenticationStrength')) -and
    $g.operator -in @('OR','AND') -and $null -eq $p.sessionControls)
}
function Get-EventAssessment($event,$mapping,$stage) {
  $app=$mapping[$stage]
  if (!$event -or !$app.client -or !$app.policy -or !$mapping.pilot -or
      $event.userId -ne $mapping.pilot -or $event.appId -ne $app.client -or
      $event.isInteractive -ne $true -or $null -eq $event.status.errorCode) {return 'Inconclusive'}
  $applied=@($event.appliedConditionalAccessPolicies | Where-Object id -eq $app.policy)
  if ($applied.Count -ne 1) {return 'Inconclusive'}
  if ($event.status.errorCode -eq 0 -and $event.conditionalAccessStatus -eq 'success' -and $applied[0].result -eq 'success'){return 'Policy satisfied'}
  if ($event.status.errorCode -ne 0 -and $applied[0].result -eq 'failure'){return 'Policy failed'}
  return 'Inconclusive'
}
function Get-PairProfile {
  $root=Split-Path $PSScriptRoot -Parent
  $app=Join-Path $root server
  $json=dotnet run --no-restore --project $app -- --describe-profile "$root/assets/method-profile.json" "$root/assets/hardware-catalog.json"
  if ($LASTEXITCODE -ne 0) {throw 'Profile validation failed. Restore the .NET project and check the JSON.'}
  return ($json | Select-Object -Last 1 | ConvertFrom-Json -AsHashtable)
}
function Get-KeyRestriction($profile) {
  if ($profile.target -cne 'securityKeys' -or !$profile.allowedAAGUIDs.Count) {throw 'A nonempty model list is required.'}
  return @{
    '@odata.type'='#microsoft.graph.fido2CombinationConfiguration'
    appliesToCombinations=@('fido2')
    allowedAAGUIDs=@($profile.allowedAAGUIDs)
  }
}
function Test-KeyStrength($strength,$restrictions,$profile) {
  return ($profile.target -ceq 'securityKeys' -and $profile.allowedAAGUIDs.Count -gt 0 -and
    $strength.policyType -eq 'custom' -and (Test-ExactSet $strength.allowedCombinations @('fido2')) -and
    $restrictions.Count -eq 1 -and $restrictions[0]['@odata.type'] -eq '#microsoft.graph.fido2CombinationConfiguration' -and
    (Test-ExactSet $restrictions[0].appliesToCombinations @('fido2')) -and
    (Test-ExactSet $restrictions[0].allowedAAGUIDs $profile.allowedAAGUIDs))
}
function Assert-Profile($mapping) {
  $profile=Get-PairProfile
  if ($profile.digest -ne $mapping.profileDigest -or $profile.profile.target -cne $mapping.target) {throw 'Profile mismatch.'}
  if ($mapping.target -ceq 'securityKeys') {
    if (!($mapping.customStrength -as [guid])){throw 'Missing custom strength.'}
    $uri="https://graph.microsoft.com/v1.0/identity/conditionalAccess/authenticationStrength/policies/$($mapping.customStrength)"
    $s=Invoke-MgGraphRequest -Uri $uri -OutputType Json | ConvertFrom-Json -AsHashtable
    $c=Invoke-MgGraphRequest -Uri "$uri/combinationConfigurations" -OutputType Json | ConvertFrom-Json -AsHashtable
    if ($c['@odata.nextLink'] -or !(Test-KeyStrength $s $c.value $profile.profile)) {throw 'Custom strength differs from the selected model list.'}
  }
}
