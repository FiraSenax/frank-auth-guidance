$ErrorActionPreference='Stop'
. "$PSScriptRoot/../azure/PairRules.ps1"
$count=0
function Check($test,$name){if(!$test){throw $name};$script:count++}
$user=[guid]::NewGuid().ToString()
$target=[guid]::NewGuid().ToString()
$other=[guid]::NewGuid().ToString()
$id=[guid]::NewGuid().ToString()
function Policy {
 @{state='enabled';conditions=@{clientAppTypes=@('all');users=@{includeUsers=@($user)};applications=@{includeApplications=@($target)}};grantControls=@{operator='OR';authenticationStrength=@{id=Get-PilotStrength proof}}}
}
function Valid($v){Test-PilotPolicy $v proof $target $user}
Check (Valid (Policy)) 'Expected policy'
Check (!(Test-PilotPolicy (Policy) guide $target $user)) 'Wrong strength'
Check (!(Test-PilotPolicy (Policy) proof $other $user)) 'Swapped app'
Check (!(Test-PilotPolicy (Policy) proof $target $other)) 'Wrong user'
Check (!(Valid $null)) 'Absent'
foreach($mode in 'disabled','enabledForReportingButNotEnforced'){
 $p=Policy;$p.state=$mode;Check (!(Valid $p)) $mode
}
$p=Policy;$p.conditions.users.includeUsers=@('All');Check (!(Valid $p)) 'All users'
$p=Policy;$p.conditions.applications.includeApplications+=@($other);Check (!(Valid $p)) 'Extra app'
$p=Policy;$p.conditions.users.excludeUsers=@($user);Check (!(Valid $p)) 'Excluded user'
$p=Policy;$p.conditions.users.includeGroups=@($other);Check (!(Valid $p)) 'Extra group'
$p=Policy;$p.conditions.platforms=@{includePlatforms=@('iOS')};Check (!(Valid $p)) 'Additional condition'
$p=Policy;$p.grantControls.builtInControls=@('mfa');Check (!(Valid $p)) 'Alternative grant'
$p=Policy;$p.conditions.clientAppTypes=@('browser');Check (!(Valid $p)) 'Client condition'
$p=Policy;$p.sessionControls=@{x=1};Check (!(Valid $p)) 'Session controls'
$p=Policy;$p.conditions.unknown=$true;Check (!(Valid $p)) 'Unexpected condition'
$m=@{pilot=$user;proof=@{client=$target;policy=$id}}
function Event {
 [pscustomobject]@{userId=$user;appId=$target;isInteractive=$true;status=@{errorCode=0};conditionalAccessStatus='success';appliedConditionalAccessPolicies=@([pscustomobject]@{id=$id;result='success'})}
}
function Assess($ev){Get-EventAssessment $ev $m proof}
Check ((Assess (Event)) -eq 'Policy satisfied') 'Success'
foreach($r in 'reportOnlySuccess','reportOnlyFailure','reportOnlyInterrupted','notApplied','notEnabled','failure'){
 $ev=Event;$ev.appliedConditionalAccessPolicies[0].result=$r;Check ((Assess $ev) -eq 'Inconclusive') $r
}
$ev=Event;$ev.status.errorCode=53003;$ev.appliedConditionalAccessPolicies[0].result='failure';Check ((Assess $ev) -eq 'Policy failed') 'Policy denied'
$ev=Event;$ev.appliedConditionalAccessPolicies=@();Check ((Assess $ev) -eq 'Inconclusive') 'Missing policy'
$ev=Event;$ev.appliedConditionalAccessPolicies[0].id=$other;Check ((Assess $ev) -eq 'Inconclusive') 'Another policy'
$ev=Event;$ev.appId=$other;Check ((Assess $ev) -eq 'Inconclusive') 'Other app'
$ev=Event;$ev.userId=$other;Check ((Assess $ev) -eq 'Inconclusive') 'Other user'
$ev=Event;$ev.status=@{};Check ((Assess $ev) -eq 'Inconclusive') 'No sign-in result'
$ev=Event;$ev.isInteractive=$false;Check ((Assess $ev) -eq 'Inconclusive') 'Noninteractive'
$ev=Event;$ev.conditionalAccessStatus='failure';Check ((Assess $ev) -eq 'Inconclusive') 'Other control failed'
$f=@{target='securityKeys';allowedAAGUIDs=@('fa2b99dc-9e39-4257-8f92-4a30d23c4118')}
$r=Get-KeyRestriction $f
$s=@{policyType='custom';allowedCombinations=@('fido2')}
Check (Test-KeyStrength $s @($r) $f) 'Correct model and method'
Check (!(Test-KeyStrength $s @() $f)) 'No model restriction'
Check (!(Test-KeyStrength $s @($r,$r) $f)) 'Extra configuration'
$s.allowedCombinations+=@('windowsHelloForBusiness')
Check (!(Test-KeyStrength $s @($r) $f)) 'WHfB must not satisfy this strength'
$s.allowedCombinations=@('fido2')
$r.allowedAAGUIDs+=@($other)
Check (!(Test-KeyStrength $s @($r) $f)) 'Extra model'
$custom=@{target='securityKeys';customStrength=$id}
Check ((Get-PilotStrength guide $custom) -eq (Get-PilotStrength guide)) 'A unchanged'
Check ((Get-PilotStrength proof $custom) -eq $id) 'Custom strength for B'
Check (!(Test-PilotPolicy (Policy) proof $target $user $custom)) 'Built-in strength wrong for hardware profile'
"Passed $count configuration and event checks."
