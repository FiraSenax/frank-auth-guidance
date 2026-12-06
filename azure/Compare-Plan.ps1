# Mirrors two enforced standalone policies in a report-only preview plan.
# Never changes the standalone policies. Omitting -Create reviews an existing plan.
[CmdletBinding()]
param([Parameter(Mandatory)][string]$StatePath,[switch]$Create)
$ErrorActionPreference='Stop'
. "$PSScriptRoot/PairRules.ps1"
$m=Get-Content -LiteralPath $StatePath -Raw|ConvertFrom-Json -AsHashtable
if (!$m.verified -or (Get-MgContext).TenantId -ne $m.tenant -or
    $m.guide.client -eq $m.proof.client -or $m.guide.policy -eq $m.proof.policy){throw 'Verify the pair first.'}
Assert-Profile $m
$base='https://graph.microsoft.com/beta/identity/conditionalAccess/plans'
function Read-Graph([string]$url) {
  $d=(Invoke-MgGraphRequest -Uri $url -OutputType Json -Method GET)|ConvertFrom-Json -AsHashtable
  if($d['@odata.nextLink']){throw 'Partial response'}
  return $d
}
function Persist{
  $m|ConvertTo-Json -Depth 26|Set-Content -LiteralPath "$StatePath.tmp"
  if(!$IsWindows){chmod 600 "$StatePath.tmp"}
  Move-Item -LiteralPath "$StatePath.tmp" -Destination $StatePath -Force
}
$rules=@()
$mode='enabledForReportingButNotEnforced'
$stages='guide','proof'
foreach($stage in $stages){
  $a=$m[$stage]
  $s=Read-Graph "https://graph.microsoft.com/v1.0/identity/conditionalAccess/policies/$($a.policy)"
  if(!(Test-PilotPolicy $s $stage $a.client $m.pilot $m)){throw "Baseline mismatch for $stage"}
  $rules+=@{
    displayName="$($m.label) - compare $stage";state=$mode
    conditions=@{applications=@{includeApplications=@($a.client)};clientAppTypes=@('all')}
    controls=@{grantControls=@{operator='OR';authenticationStrength=@{id=Get-PilotStrength $stage $m}}}
  }
}
$name="$($m.label) - comparison"
$description="Report-only equivalent of the dedicated pilot $($m.run)"
if(!$m.plan){
  if (!$Create) {throw 'No comparison plan. Use -Create to add it.'}
  if ((Read-Graph $base).value | Where-Object displayName -eq $name) {throw 'Name collision'}
  $plan=@{displayName=$name;description=$description;owners=@($m.pilot)
    sharedConditions=@{users=@{includeUsers=@($m.pilot)}};rules=$rules}
  $p=Invoke-MgGraphRequest -Uri $base -Method POST -ContentType application/json -Body ($plan|ConvertTo-Json -Depth 28) -OutputType PSObject
  $m.plan=$p.id
}
$m.planVerified=$false
Persist
$p=Read-Graph "$base/$($m.plan)"
$s=$p.sharedConditions
if ($p.description -ne $description -or !(Test-OnlyProperties $s @('users','clientAppTypes')) -or !(Test-ExactSet $s.clientAppTypes @('all')) -or
  !(Test-OnlyProperties $s.users @('includeUsers')) -or !(Test-ExactSet $s.users.includeUsers @($m.pilot)) -or $p.rules.Count -ne 2){
  throw 'Review the shared scope and rules.'
}
foreach($stage in $stages){
  $a=$m[$stage]
  $match=@($p.rules|Where-Object {$_.conditions.applications.includeApplications -contains $a.client})
  if($match.Count -ne 1){throw "Rule count for $stage"}
  $rule=$match[0]
  if($rule.state -ne $mode -or !(Test-OnlyProperties $rule.conditions @('applications','clientAppTypes')) -or
     !(Test-OnlyProperties $rule.controls @('grantControls'))){throw "Rule shape for $stage"}
  # Reuse the narrow standalone validator on the known shape of this pair.
  # Effective users come only from the parent. State was checked separately above.
  $cond=@{users=$s.users;applications=$rule.conditions.applications;clientAppTypes=$rule.conditions.clientAppTypes}
  if (!(Test-PilotPolicy @{state='enabled';conditions=$cond;grantControls=$rule.controls.grantControls} $stage $a.client $m.pilot $m)){throw "Rule controls for $stage"}
  $a.rule=$rule.id
}
$m.planVerified=$true
$m.planVerifiedUtc=[DateTimeOffset]::UtcNow.ToString('o')
Persist
Write-Output 'Plan verified with two report-only rules and one shared user.'
