# Read-only event review. The application never receives audit or policy read access.
[CmdletBinding()]
param(
  [Parameter(Mandatory)][string]$StatePath,
  [Parameter(Mandatory)][ValidateSet('guide','proof')][string]$Stage,
  [Parameter(Mandatory)][guid]$Reference,
  [ValidateRange(1,1440)][int]$Minutes=60
)
$ErrorActionPreference='Stop'
. "$PSScriptRoot/PairRules.ps1"
$m=Get-Content -Raw -LiteralPath $StatePath|ConvertFrom-Json -AsHashtable
$a=$m[$Stage]
if((Get-MgContext).TenantId -ne $m.tenant -or !$m.verified -or $Reference -eq [guid]::Empty){throw 'Check the tenant, configuration and reference.'}
Assert-Profile $m
$policy=(Invoke-MgGraphRequest -Uri "https://graph.microsoft.com/v1.0/identity/conditionalAccess/policies/$($a.policy)" -OutputType Json) | ConvertFrom-Json -AsHashtable
if(!(Test-PilotPolicy $policy $Stage $a.client $m.pilot $m)){throw 'Current policy differs from the pilot specification.'}
$since=[DateTimeOffset]::UtcNow.AddMinutes(-$Minutes).ToString('yyyy-MM-ddTHH:mm:ssZ')
$filter=[uri]::EscapeDataString("createdDateTime ge $since and correlationId eq '$Reference'")
$url="https://graph.microsoft.com/v1.0/auditLogs/signIns?`$filter=$filter"
$rows=Invoke-MgGraphRequest -Uri $url -OutputType PSObject
if($rows.'@odata.nextLink'){throw 'Partial evidence'}
$events=@($rows.value|Where-Object {$_.userId -eq $m.pilot -and $_.appId -eq $a.client -and $_.correlationId -eq $Reference})
if(!$events.Count){throw 'Inconclusive. No matching event in this window. Sign-in logs can arrive late.'}
foreach ($ev in $events) {
  $own=@($ev.appliedConditionalAccessPolicies|Where-Object id -eq $a.policy)
  $rules=@($ev.appliedConditionalAccessPolicies|Where-Object {$a.rule -and $_.id -eq $a.rule})
  [pscustomobject]@{
    App=$Stage;Utc=$ev.createdDateTime;Interactive=$ev.isInteractive
    SignInCode=$ev.status.errorCode
    Policy=if($own.Count -eq 1){$own[0].result}else{'Unavailable'}
    PlanRule=if($rules.Count -eq 1){$rules[0].result}else{'Unavailable'}
    Assessment=(Get-EventAssessment $ev $m $Stage)
  }
}
