# Run the two-app pilot on Azure Free F1

A person can register a passkey on a laptop and leave the laptop at home. This pilot lets them open a guide with the built-in MFA strength (app A) and try their current device against the built-in phishing-resistant MFA strength (app B). Both confidential web apps request an ID token and have separate audiences, callbacks, managed identities and local sessions. The protected operation on B is opening its signed-in result. The public landing pages work without signing in.

One Linux F1 plan hosts both websites on the default Azure HTTPS names. Availability depends on subscription and region. The shared compute has CPU quotas, cold starts and no SLA. A restart discards in-memory sessions. Keep the original B1 and Front Door templates for separate deployments. No custom domain, Front Door, storage account or paid monitoring is required here. Conditional Access requires appropriate Microsoft Entra licensing for the pilot user. The policy plan is a preview feature. [Hosting plans](https://learn.microsoft.com/en-us/azure/app-service/overview-hosting-plans) · [Authentication strengths](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-strengths)

## Provision the two hosts with sign-in disabled

Use an operator workstation with the .NET 10 SDK, PowerShell 7.4+, Microsoft.Graph.Authentication, a current Azure CLI with Bicep support, Bash and zip/unzip. Run the following in one PowerShell session at the project root. Use a new resource group and a globally unique site prefix. The pilot’s directory object ID is the user ID in the **resource tenant**. The private working directory stores identifiers for verification and retirement. Keep it outside the repository and web root. Use a location with F1 Linux capacity. If the quota check fails, try another eligible region before creating resources. The template only declares the Free SKU.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$tenant = [guid](Read-Host 'Tenant ID')
$subscription = [guid](Read-Host 'Subscription ID')
$pilot = [guid](Read-Host 'Pilot user object ID')
$prefix = Read-Host 'New web app name prefix'
if ($prefix -notmatch '^[a-z][a-z0-9-]{1,42}[a-z0-9]$') { throw 'Invalid name' }
$group = "$prefix-pilot-rg"
$region = 'westeurope'
$private = New-Item -Type Directory -Path (Join-Path $HOME "$prefix-pilot-state")
if (!$IsWindows) { chmod 700 $private.FullName }
$sites = Join-Path $private.FullName sites.json
$state = Join-Path $private.FullName pair.json
az login --tenant $tenant --output none
az account set --subscription $subscription
$selected = az account show | ConvertFrom-Json
if ($selected.tenantId -ne $tenant -or $selected.id -ne $subscription) { throw 'Context mismatch' }
if ((az group exists -n $group) -ne 'false') { throw 'Use a new group' }
az group create -n $group -l $region --output none
$deployment = @('-g', $group, '-n', 'authguidance', '--template-file', 'azure/pilot.bicep')
$params = @("prefix=$prefix", "pilotObjectId=$pilot")
az deployment group validate @deployment --parameters @params --output none
az deployment group create @deployment --parameters @params --query properties.outputs.applications.value -o json | Set-Content $sites
```

## Choose a profile before provisioning the pair

The deployed profile is `assets/method-profile.json`. The default uses the built-in phishing-resistant MFA strength. Its `visibleMethods` field filters supported method families in the setup cards and personal inventory. It has no effect on the strength in Entra. The guide may still show other and recovery methods. The static pages work as a complete reference when JavaScript or the profile is unavailable.

For a **separate** model-restricted pilot, download the JSON from **Policy lab → Profile studio → Security keys only** or copy the example `profiles/security-keys.json` to `assets/method-profile.json` before running the operator scripts. The same file is consumed by the checker and provisioning code. An empty or unrecognised model list fails validation. The catalog contains two example AAGUIDs from [Microsoft’s hardware key list](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-fido2-hardware-vendor). A commercial product family can include several identifiers. Review the exact ones for your fleet and extend `assets/hardware-catalog.json` from trusted metadata as needed. Never publish tenant-specific files.

For this profile the operator creates a dedicated custom authentication strength allowing only `fido2`, plus a `fido2CombinationConfiguration` with the exact `allowedAAGUIDs`. The policy on B and its matching comparison rule reference that same strength. A keeps its MFA baseline. The verifier checks the strength and model list. At startup, both workers compare the packaged profile’s SHA-256 with the verified configuration digest. Re-run the operator checks after policy changes. This digest binds the file to the provisioning review. It cannot detect later changes in Entra on its own. For a new target or model list, create a fresh pair and verify it before retiring the prior deployment. Remove a retired custom strength only once no other policy references it.

**Hardware provenance needs its own evidence.** In the guide, Windows Hello and unlisted models fall outside this target. Listed FIDO2 registrations with Graph attestation level `attested` are candidates. A missing model ID or unestablished attestation on a listed model gives an unknown result. The actual CA strength checks the method and model. For a hardware assurance requirement, an administrator must also enforce attestation at registration for the intended population and review prior registrations. Enabling attestation later has no retroactive effect. The pilot scripts leave the tenant’s registration policy unchanged. Verify sign-in with an approved key and with an out-of-profile method before rollout. [Advanced options](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-strength-advanced-options) · [Registration and attestation](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-authentication-passkeys-fido2)

## Register, assign, protect and verify

Review the sites file against the two outputs of your own deployment. A managed identity’s principal ID is the subject of the federation credential. Its client ID selects the identity on the worker. The trust in each registration must point to its own worker. [Microsoft.Identity.Web federation](https://learn.microsoft.com/en-us/entra/msidweb/authentication/certificateless)

Use time-limited administrative roles for provisioning. The Graph operator needs permission to create applications, assign a user, grant delegated consent and administer Conditional Access. Use an appropriately approved combination of application and Conditional Access administrator roles and the corresponding delegated scopes. Complete any PIM activation before signing in to Graph PowerShell. The web apps receive none of the operator permissions. Create the objects once with `-Apply`. It creates **enabled policies** targeting the one named user and one new application per policy. The existing policies on the tenant remain in effect. A blocked pilot can still access the public guides. The procedure does not add or remove any sign-in method.

```powershell
dotnet restore server --locked-mode
$scopes = 'Application.ReadWrite.All','AppRoleAssignment.ReadWrite.All','DelegatedPermissionGrant.ReadWrite.All','Policy.Read.All','Policy.ReadWrite.ConditionalAccess'
Connect-MgGraph -TenantId $tenant -Scopes $scopes -ContextScope Process
$pair = @{ Tenant=$tenant; Pilot=$pilot; SitesPath=$sites; StatePath=$state; Label="$prefix pilot" }
./azure/Configure-Pair.ps1 @pair -Apply
./azure/Configure-Pair.ps1 @pair
```

Each enterprise app requires assignment, with only the pilot assigned. Each .NET worker also checks the tenant and user object ID in the validated ID token. Consent is principal-specific. A receives the delegated permission UserAuthenticationMethod.Read to read the signed-in user’s supported method records. B requests OIDC sign-in and has no method inventory grant. The configuration review checks both policies, both assignments, the two federated credentials, declared API permissions and consent. It writes the verified state into the private state file. Without `-Apply` it only reads Entra. If a just-created service principal has not propagated or consent is still replicating, repeat with the **same** private state after a short wait. On a mismatch, inspect the dedicated objects. A request interrupted between a Graph write and the local save can require manual reconciliation. Keep live sign-in disabled until the read-back succeeds.

## Compare a preview plan

Optional. The following creates one plan with two **report-only** rules through the beta API. The user is shared. The resources and strengths are set per rule. Sharing both resources would make both rules apply to both apps. There is no switch to enable the rules in this script. The standalone policies enforce independently. [Policy plan semantics](https://learn.microsoft.com/en-us/entra/identity/conditional-access/concept-conditional-access-policy-plans)

```powershell
./azure/Compare-Plan.ps1 -StatePath $state -Create
./azure/Compare-Plan.ps1 -StatePath $state
./azure/Test-Targeting.ps1 -StatePath $state
```

What If tests eight applicability results across two simulated macOS/browser sign-ins. It does not test the physical credential, application callback or consent. Additional existing policies can apply. For a different client, repeat the evaluation with the appropriate inputs. Verify actual policy results separately.

## Build and release

```powershell
dotnet restore server --locked-mode
dotnet run --project server --no-restore -- --self-test
bash azure/package.sh
$zip = 'build/auth-guidance-app.zip'
Get-FileHash $zip -Algorithm SHA256
$m = Get-Content $state -Raw | ConvertFrom-Json
if (!$m.verified -or $m.tenant -ne $tenant -or $m.pilot -ne $pilot) { throw 'Verification required' }
$hosts = Get-Content $sites -Raw | ConvertFrom-Json
foreach ($site in $hosts) {
  az webapp deploy -g $group -n $site.name --type zip --src-path $zip --output none
}
$enable = @("guideClientId=$($m.guide.client)", "proofClientId=$($m.proof.client)", "profileDigest=$($m.profileDigest)", 'live=true')
az deployment group create @deployment --parameters @params @enable --output none
Disconnect-MgGraph
```

The package contains a fixed list of public files. The server adds only public routes and assets. Keep the source archive separate from the deployment package. If a cold deployment times out, check its actual deployment status in App Service before retrying. Microsoft documents the [asynchronous publish API](https://learn.microsoft.com/en-us/azure/app-service/deploy-zip) with Entra authentication. Keep SCM and FTP basic publishing disabled.

## Test the user journey

1. Open /api/config on both sites. Expect live mode, different roles, reciprocal peer origins and inventory enabled only on A. Anonymous /api/readiness returns 401 on both sites.
2. On A open /checker.html and sign in with the assigned user. Compare the returned groups with Security info for that account. Missing data stays unavailable. A registration indicates a method associated with an account. It says nothing about where the device is.
3. Follow the test link to B and sign in. B establishes a separate session and has no inventory. A previous strong authentication may satisfy the policy. Inspect the exact policy in the sign-in log. A successful app session alone does not identify the applied policy or prove a fresh, physical action.
4. For a negative control, have the authorised pilot start in a clean browser with only an ordinary MFA method available. Keep all existing tenant protections intact. If the baseline permits the method, A should open. B should ask for a qualifying method or deny access. A cancellation or a generic error alone is inconclusive. Use the exact applied-policy results for the request. Never remove the pilot’s recovery methods for this test.
5. Confirm local sign-out separately on each host. The paired sign-out ends only that app session. The Microsoft SSO session remains available. /api/readiness should return 401 in the signed-out browser.
6. Deactivate temporary administrator roles after verification. Store only aggregated outcomes in public examples. Keep account data, correlation IDs and logs private.

## Roll back or retire

Re-run the deployment with the base parameters and `live=false` to stop new sign-ins and disable the personal result API on both hosts. Roll back an application build by redeploying the last verified ZIP to both sites. Re-run the configuration and HTTP checks before enabling sign-in.

For retirement, first disable live operation. In Entra, check the saved IDs and remove the dedicated comparison plan and the two dedicated standalone policies. Retire the two app registrations, verify their enterprise apps and grants are removed, and delete the dedicated Azure group after checking its contents. Keep all shared policies, the production DNS and the user’s credentials intact. Do not use display names as deletion criteria.

## Match a result to the event

Expand **Find this sign-in in Entra** in the signed-in checker. Copy the correlation ID privately. Sign in again to Graph PowerShell as an operator with audit log and policy read access and a supported role. The script reviews the reference, pilot, application, enabled policy and its applied result. Delayed or incomplete evidence is inconclusive. The preview rule is reported separately. The web apps never receive access to audit logs.

```powershell
Connect-MgGraph -TenantId $tenant -Scopes 'AuditLog.Read.All','Policy.Read.All' -ContextScope Process
$reference = [guid](Read-Host 'Correlation ID from app B')
./azure/Get-PairEvidence.ps1 -StatePath $state -Stage proof -Reference $reference
Disconnect-MgGraph
```

For A use its own reference with `-Stage guide`. Review Authentication Details separately to learn whether an earlier authentication was accepted. The [method list](https://learn.microsoft.com/en-us/graph/api/authentication-list-methods?view=graph-rest-1.0) is a supported subset. The guide labels unrecognised records as unclassified. A certificate configured for multifactor CBA can satisfy the built-in strength, but the inventory cannot establish its presence and binding. Collapsed entries outside the guide selection retain a family and count without identifying credential details.
