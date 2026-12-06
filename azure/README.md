# Run Authguidance on Azure

Deploy the public pages and the live Entra advisor together. A single Linux App Service instance hosts ASP.NET Core. The browser signs in to your Entra tenant. The server uses a delegated Microsoft Graph token to read the current user's registered methods. A user-assigned managed identity supplies the application credential through federation.

## Before you start

Use a dedicated resource group in Azure public cloud, an Azure subscription in the same tenant as your app registration, a current Azure CLI with Bicep support, the .NET 10 SDK, Bash, zip and unzip. Run the commands from the extracted project root. Your Azure operator needs permission to create the resource group, App Service plan, web app and managed identity, and to assign that identity to the web app. Your Entra operator needs permission to register an app, configure its credentials and arrange consent in this tenant.

The template creates a **billable Basic B1 App Service plan with one Linux worker**. Check availability, subscription quota and regional pricing before deploying. Single-instance hosting suits a pilot. The adapter keeps its token cache and session protection keys in process memory, so a restart or release signs users out. Multiple instances need shared session protection and a distributed token cache. [App Service pricing](https://azure.microsoft.com/en-us/pricing/details/app-service/linux/)

## 1. Register the web app

1. In the Microsoft Entra admin center, open **Entra ID › App registrations › New registration**. Select **Accounts in this organizational directory only**. Save the **Application (client) ID** and **Directory (tenant) ID**.
2. Under **API permissions**, add **Microsoft Graph › Delegated permissions › UserAuthenticationMethod.Read**. Remove the default User.Read permission if present. The advisor requests the signed-in user's methods. Arrange user or administrator consent according to your tenant's policy. [Graph permissions for reading your own methods](https://learn.microsoft.com/en-us/graph/api/authentication-list-methods)
3. For a limited rollout, in **Enterprise applications › your app › Properties**, set **Assignment required?** to **Yes**, then assign the pilot users or group under **Users and groups**. The static guide will remain public. Add the Web redirect URIs and federated credential after Azure supplies the hostname and managed identity in step 3. [Entra app registration](https://learn.microsoft.com/en-us/entra/identity-platform/quickstart-register-app)

## 2. Provision the Azure resources

Pick an available web app name using lowercase letters, numbers and hyphens. Replace the three placeholders below. The application ID is public configuration.

```bash
az login
az account set --subscription '<subscription ID>'
az account show --query '{subscription:name,tenant:tenantId}' -o table

group='authguidance-pilot-rg'
region='westeurope'
app='<globally available web app name>'
client_id='<application client ID>'
az webapp list-runtimes --os linux -o tsv | grep -i dotnet
az group create --name "$group" --location "$region"
az deployment group what-if --resource-group "$group" \
  --template-file azure/main.bicep --parameters appName="$app" appClientId="$client_id"
az deployment group create --name authguidance --resource-group "$group" \
  --template-file azure/main.bicep --parameters appName="$app" appClientId="$client_id"

site_host=$(az deployment group show --name authguidance --resource-group "$group" \
  --query properties.outputs.hostname.value -o tsv)
az deployment group show --name authguidance --resource-group "$group" \
  --query properties.outputs -o json
```

Confirm the CLI tenant matches your registration and the listed Linux stacks include .NET 10 before creating resources. The Bicep template owns the web app settings, requires HTTPS, turns off basic publishing credentials and starts the published DLL. Use the returned hostname for sign-in. [App Service .NET runtime settings](https://learn.microsoft.com/en-us/azure/app-service/configure-language-dotnetcore)

## 3. Connect the managed identity and callbacks

1. In your app registration, open **Certificates & secrets › Federated credentials › Add credential**. Choose **Managed identity** and select the **user-assigned** identity named in the deployment output. Name the credential, for example `authguidance-host`.
2. Verify that the issuer is `https://login.microsoftonline.com/<tenant-id>/v2.0`, the subject is the output **identityPrincipalId**, and the audience is `api://AzureADTokenExchange`. Save. Allow a few minutes for propagation. The Bicep settings supply the identity's *client* ID to Microsoft.Identity.Web, while the trust uses the identity's *principal* ID. [Configure credential federation](https://learn.microsoft.com/en-us/entra/msidweb/authentication/certificateless)
3. Under **Authentication › Add a platform › Web**, register both URLs printed below. Keep the platform's implicit grant checkboxes cleared. The server uses the authorization code flow. Leave App Service's built-in Authentication feature disabled for this setup so the application handles the callbacks.

```bash
printf 'https://%s/signin-oidc\nhttps://%s/signout-callback-oidc\n' "$site_host" "$site_host"
```

## 4. Build and deploy

```bash
bash azure/package.sh
az webapp deploy --resource-group "$group" --name "$app" \
  --type zip --src-path build/auth-guidance-app.zip
```

The build script restores the locked dependencies, publishes the .NET app and places a selected set of public files in `public/`. The resulting ZIP has `AuthGuidance.dll` at its root. Keep a copy to roll back a release. Use Azure CLI 2.48.1 or later for Entra-authenticated ZIP deployment with SCM basic authentication disabled. [ZIP deployment](https://learn.microsoft.com/en-us/azure/app-service/deploy-zip) · [Deployment authentication](https://learn.microsoft.com/en-us/azure/app-service/configure-basic-auth-disable)

## 5. Verify the pilot

```bash
curl -fsS "https://$site_host/api/config"
curl -sS -o /dev/null -w '%{http_code}\n' "https://$site_host/api/readiness"
```

Before enabling a context, expect `live: true`, `checkAvailable: false`, and HTTP `401` for the anonymous readiness request. Open the homepage and a setup guide. Sign in through **Sign-in checker** as an assigned pilot user, review consent, and compare the grouped method inventory with the account's Microsoft Security info. Complete sign-out and verify that the checker offers sign-in again.

### Enable the optional phishing-resistant check

The stand-alone inventory works without a Conditional Access policy. To verify a session against a phishing-resistant requirement, the tenant needs the appropriate Conditional Access license and an administrator who can publish a dedicated authentication context and an enabled policy.

1. Publish a dedicated authentication context under **Entra ID › Conditional Access › Authentication context**. Record its ID (`c1` through `c99`).
2. Target that context in a policy requiring the built-in **Phishing-resistant MFA** authentication strength. Test the policy with the intended pilot identities and ensure every account permitted to use the checker is covered. Review exclusions, alternative grants and policy state with the policy owner. An uncovered context can still appear in a token.
3. After confirming enforcement, re-run the Bicep deployment with its additional parameter. Retain the same parameters on future infrastructure deployments. If you have an enrollment request page, you may also supply `activationUrl='<https URL>'`.
4. Check that `/api/config` reports `checkAvailable: true`. Test with a pilot user who can satisfy the policy and a pilot user who cannot. Inspect the Entra sign-in logs for the Conditional Access outcome. An unqualified session must never display a confirmed result. Clear the app's context setting if policy coverage changes. [Authentication context behavior](https://learn.microsoft.com/en-us/entra/identity-platform/developer-guide-conditional-access-authentication-context)

```bash
context_id='<your verified context ID>'
az deployment group create --name authguidance --resource-group "$group" \
  --template-file azure/main.bicep \
  --parameters appName="$app" appClientId="$client_id" phishingResistantContext="$context_id"
```

## Serve a custom domain with Azure-managed HTTPS

The default App Service URL already has platform-managed HTTPS. For a public subdomain pointed directly at this app, Azure can issue and renew a free **App Service Managed Certificate**. The steps below use a new hostname, such as `auth.example.org`, in a public DNS zone you control. If visitors will reach the app through Front Door, follow the [Front Door Standard and Premium guide](../front-door.html) for edge TLS instead.

1. Get the DNS values from Azure and choose your real subdomain.

   ```bash
   custom_host='auth.example.org'
   az webapp show -g "$group" -n "$app" \
     --query '{cname:defaultHostName,verification:customDomainVerificationId}' -o json
   ```

2. At your DNS provider, create a **CNAME** named `auth` pointing **directly** at the returned default hostname, and a **TXT** named `asuid.auth` containing the returned verification value. Names are relative to the `example.org` zone. Disable any proxying or CNAME flattening for this subdomain. Allow the DNS changes to propagate, then confirm the domain in App Service. [Map an App Service custom hostname](https://learn.microsoft.com/en-us/azure/app-service/app-service-web-tutorial-custom-domain)

   ```bash
   dig +short CNAME "$custom_host"
   dig +short TXT "asuid.$custom_host"
   az webapp config hostname add -g "$group" --webapp-name "$app" --hostname "$custom_host"
   ```

3. Issue a free managed certificate with a recognizable resource name. The command can take several minutes. Read the thumbprint after issuance and add an SNI binding for the exact hostname. The web app already enforces HTTPS through Bicep. You can also use **App Service › Custom domains › Add binding › Create App Service Managed Certificate › SNI SSL**. [Issue a managed certificate](https://learn.microsoft.com/en-us/azure/app-service/configure-ssl-certificate) · [Bind a custom domain](https://learn.microsoft.com/en-us/azure/app-service/configure-ssl-bindings)

   ```bash
   cert_name="${app}-custom-tls"
   az webapp config ssl create -g "$group" -n "$app" \
     --hostname "$custom_host" --certificate-name "$cert_name"
   thumbprint=$(az webapp config ssl list -g "$group" \
     --query "[?name=='$cert_name'].thumbprint | [0]" -o tsv)
   test -n "$thumbprint" && az webapp config ssl bind -g "$group" -n "$app" \
     --hostname "$custom_host" --certificate-thumbprint "$thumbprint" --ssl-type SNI
   ```

4. In the app registration's **Authentication › Web** settings, add `https://auth.example.org/signin-oidc` and `https://auth.example.org/signout-callback-oidc` using your real custom host. Set the canonical origin using the Bicep parameter below. Carry forward any optional settings you already enabled (including `phishingResistantContext` and `activationUrl`) every time you redeploy the template.

   ```bash
   az deployment group create --name authguidance --resource-group "$group" \
     --template-file azure/main.bicep \
     --parameters appName="$app" appClientId="$client_id" publicHost="$custom_host"
   curl -fsS "https://$custom_host/api/config"
   curl -sSI "http://$custom_host/"
   ```

5. Expect a successful HTTPS response with a trusted certificate and an HTTP redirect to HTTPS. Visit the checker using the custom hostname in a fresh browser session. Complete sign-in and sign-out, watching for the same hostname on the callbacks. Direct users to this canonical address. Retire the old hostname's callback URLs after the transition.

App Service maintains the binding through renewal. Keep the public CNAME direct and the domain binding in place. Retain the ownership-verification TXT record. Check your DNS CAA policy if issuance fails. Azure's current documentation identifies DigiCert as the issuer. This certificate covers a single hostname up to 64 characters. Wildcards and private DNS zones are unsupported. For a zone apex, follow the separate A-record instructions in Microsoft's guide. [Managed certificate prerequisites](https://learn.microsoft.com/en-us/azure/app-service/configure-ssl-certificate)

## Put Front Door in front of the origin

Use the [Front Door Standard and Premium guide](../front-door.html) for the architecture and cutover sequence. The App Service template accepts the following settings.

| Parameter | Effect |
| --- | --- |
| `publicHost` | Sets the canonical external hostname used for callback URLs. App Service still accepts its default origin host header. |
| `frontDoorProfileId` | Uses the Front Door **profile GUID** (the `frontDoorId` property). The public app endpoint allows the `AzureFrontDoor.Backend` service tag only in combination with the matching `x-azure-fdid` header. Unmatched public requests are denied. |
| `publishRunnerCidr` | Limits SCM access to a deployment runner's static public egress CIDR. The SCM endpoint has independent access rules and continues to require authenticated publishing. Set this before restricting public SCM access so future releases have a tested path. |
| `disablePublicOrigin` | Set to `true` after the Premium origin's Private Link connection is approved and tested. This also cuts off public SCM access. Establish a separate App Service private endpoint reachable by the deployment runner, with private DNS records for both the app and SCM. The Front Door managed private endpoint belongs to Front Door's network. |

Keep a parameter file for each installation with **all** selected topology, hostname and policy values. Supply that file on each subsequent infrastructure deployment. Omitting earlier restrictions applies their defaults. [App Service origin and SCM restrictions](https://learn.microsoft.com/en-us/azure/app-service/app-service-ip-restrictions) · [App Service private endpoints and SCM DNS](https://learn.microsoft.com/en-us/azure/app-service/overview-private-endpoint)

## Operate and troubleshoot

| Symptom | What to check |
| --- | --- |
| App startup fails | Confirm the selected Linux runtime is .NET 10, the ZIP has the DLL at the root and `public/assets/` exists. Inspect App Service **Deployment Center › Logs** and **Log stream**. |
| Redirect URI mismatch | Compare the HTTPS origin and callback path in **Authentication › Web** to the deployment hostname. For a custom domain, check the certificate binding, the `publicHost` Bicep parameter and both registered callback URLs. |
| Token exchange fails | Confirm the identity remains attached to the web app. Check the tenant, federated subject, audience and app client ID. Retry after federation changes propagate. |
| Sign-in succeeds but inventory is unavailable | Check delegated Graph permission, consent, outbound Graph connectivity and whether the pilot user's session was interrupted by a restart. Sign out and sign in again. |
| Checker cannot confirm a session | Compare the configured context ID, the published context, policy scope and the user's Entra sign-in log. A registered credential alone cannot confirm how the user signed in. |
| Deployment fails with 401/403 | Check the selected subscription and CLI identity's permissions to publish this App Service. Use a current Azure CLI. |
| Users must sign in after a release | Expected for a single-instance process with ephemeral session keys and an in-memory token cache. |

Keep at least one previous build ZIP. To roll back application code, run the step 4 deployment command with the previous ZIP and repeat step 5. Review the dependency lock file, runtime support status and Conditional Access policy coverage before an upgrade. Limit production diagnostics to what you need, and keep tokens, authorization headers and authentication records out of logs.

## Handoff for a personal frank.cloud pilot

Use a separate deployment workstation or CI runner for the future personal-tenant test. Transfer the source ZIP through your normal release channel, record its SHA-256 digest, and verify the digest after transfer. Extract it on that host and build the deployment ZIP there with `bash azure/package.sh`. Keep that exact build for the pilot and a previous working release for rollback.

- Authenticate to the **personal** tenant on the target host with `az login --tenant '<personal tenant ID>'`. Select the intended subscription, then check its subscription ID and tenant ID with `az account show --query '{subscription:id,tenant:tenantId}' -o table`. Stop if either points to a different directory.
- Use dedicated pilot resources and assign only the pilot group to the enterprise application. `auth-pilot.frank.cloud` is a proposed unused hostname. Check the name is free in the DNS zone and add records for that subdomain only. The existing apex and production site keep their current DNS records.
- Choose direct App Service or Front Door before creating DNS records. For direct hosting follow **Serve a custom domain with Azure-managed HTTPS**. For edge hosting follow the [Front Door guide](../front-door.html). Use the actual deployment outputs for the CNAME target and verification value.
- Register the pilot hostname’s sign-in and signed-out callback URLs. From the target environment, verify HTTPS, anonymous 401 behavior, assigned-user sign-in, inventory, sign-out and the optional authentication-context check. Record the deployed build digest, policy outcome and hostname so the next operator can reproduce the pilot.
- To roll back, redeploy the previous build and repeat the same checks. When retiring this pilot, remove its DNS routing first, then its domain binding, dedicated resources and Entra registration. Review shared policies and group memberships before changing them.

## Retire the pilot

Review the resource group's contents in Azure. If the group is dedicated to this pilot, deleting it removes the app, its managed identity and the billable plan. Stopping only the app leaves the plan billable. In Entra, separately retire the dedicated registration and assignments, then review any dedicated context and policy with their owner. Keep policies or contexts used by another application.
