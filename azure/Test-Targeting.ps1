[CmdletBinding()]
param([Parameter(Mandatory)][string]$StatePath)
$ErrorActionPreference='Stop'
$m=Get-Content -LiteralPath $StatePath -Raw|ConvertFrom-Json -AsHashtable
if((Get-MgContext).TenantId -ne $m.tenant -or !$m.verified -or !$m.planVerified){throw 'Verify both configurations in this tenant first.'}
$root='https://graph.microsoft.com/beta/identity/conditionalAccess/evaluate'
$failed=$false
foreach($stage in 'guide','proof'){
  $body=@{
    signInIdentity=@{'@odata.type'='#microsoft.graph.userSignIn';userId=$m.pilot}
    signInContext=@{'@odata.type'='#microsoft.graph.applicationContext';includeApplications=@($m[$stage].client)}
    signInConditions=@{devicePlatform='macOS';clientAppType='browser'}
    appliedPoliciesOnly=$false
  }
  $d=Invoke-MgGraphRequest -Uri $root -Method POST -Body ($body|ConvertTo-Json -Depth 15) -ContentType 'application/json' -OutputType PSObject
  if($d.'@odata.nextLink'){throw 'Partial evaluation'}
  foreach($target in 'guide','proof'){
    foreach($kind in 'policy','rule'){
      $id=$m[$target][$kind]
      $rows=@($d.value|Where-Object id -eq $id)
      if(!$id -or $rows.Count -ne 1 -or $rows[0].policyApplies -isnot [bool]) { $result='Inconclusive';$failed=$true }
      else {
        $applies=$rows[0].policyApplies
        $result=if($applies){'Applies'}else{'Outside scope'}
        if ($applies -ne ($stage -eq $target)) {$failed=$true}
      }
      [pscustomobject]@{Requested=$stage;Target=$target;Kind=$kind;WhatIf=$result}
    }
  }
}
if($failed){throw 'What If did not establish the expected mapping. Review the event logs.'}
