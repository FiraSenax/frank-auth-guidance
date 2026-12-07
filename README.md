# Authguidance by frank.cloud

[Employee walkthrough](https://frank.cloud/blog/two-entra-apps-passkey-rollout#employee-route) · [Download the static guide](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.5.0/authguidance-static.zip) · [Download the source build kit](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.5.0/authguidance-build-kit.zip)

## Try the static guide

Open `index.html` from the extracted static ZIP. Choose a Windows PC without Hello for Business, a Mac using password-based Platform SSO, an Authenticator account with Phone Sign-in, or a FIDO2 security key. The checker shows fictional registrations. App A opens a sample inventory. The App B example shows how the target policy would apply.

For the profile editor, readiness checklist and all other features, serve the extracted files on localhost or ordinary HTTPS webspace. [Local preview and build instructions](BUILD.md#run-the-static-website).

## Deploy the live pair in your tenant

Use the [two-app F1 runbook](azure/PILOT.md) if employees need to read their own registrations and rehearse a real sign-in. Build the .NET server from source and deploy it to two hosts with separate identities, app registrations and Conditional Access policies. The F1 template uses a different managed identity for each role. On conventional hosting, keep the confidential client's credential outside the web root in a protected server-side store.

![The guide with separate readiness and sign-in checks](https://raw.githubusercontent.com/FiraSenax/frank-auth-guidance/v1.5.0/docs/portal.webp)

App A reads the signed-in employee's supported methods under baseline MFA. App B tests the selected strength against its own resource ID. The optional Policy Plan mirrors the two enforced policies in report-only mode. Start with the [built-in strength profile](https://github.com/FiraSenax/frank-auth-guidance/blob/v1.5.0/profiles/phishing-resistant.json) or adapt the [approved FIDO2 key example](https://github.com/FiraSenax/frank-auth-guidance/blob/v1.5.0/profiles/security-keys.json). The static guide's **Policy lab → Profile studio** exports the corresponding JSON. Review hardware attestation separately.

## Choose a hosting design

The guide includes a sizing calculator, evidence checklists for workforce, privileged and FIPS use cases, and six architecture diagrams using official Microsoft icons. The F1 template provisions the paired apps. The Medium and Best reference designs show filtered public origins and private origins respectively. The original source reconstruction illustrates Front Door Standard, P1v3 compute and private storage and vault connections. [Hosting comparison in the article](https://frank.cloud/blog/two-entra-apps-passkey-rollout#hosting-options) · [Architecture diagrams](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.5.0/authguidance-architecture.zip) · [Microsoft icon terms](https://github.com/FiraSenax/frank-auth-guidance/blob/v1.5.0/tools/architecture-icons/NOTICE.md).

Four method sheets illustrate Windows Hello for Business, macOS Platform SSO with Secure Enclave, a mobile passkey and a FIDO2 key. [Download the four sheets](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.5.0/authguidance-methods.zip) · [Complete gallery and artwork](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.5.0/authguidance-visuals.zip).

## What can my method do?

Compare the built-in strength with an approved-key policy in the article, or choose a fictional account in the local checker. [Interactive method comparison](https://frank.cloud/blog/two-entra-apps-passkey-rollout#method-profile).

The first app uses delegated `UserAuthenticationMethod.Read` on Microsoft Graph. Each supported registration gets a plain-language explanation and a separate assessment against the target. For example, an Authenticator passkey resists phishing and a push approval can be relayed. A missing or unfamiliar method stays unassessed. The second app makes its own sign-in request. See [Microsoft’s API reference](https://learn.microsoft.com/en-us/graph/api/authentication-list-methods?view=graph-rest-1.0) and [method combinations](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-strengths).

## Start with the guide

The links below point to files in the kit. Open the static ZIP on localhost for its interactive features. The optional live adapter and Entra registration steps are for an organization deploying its own pair.

| If you are… | Start here |
| --- | --- |
| Planning a pilot or deciding whether a cohort can move to enforcement | [Organization migration playbook](migration.html) |
| Helping someone register Windows Hello, a Mac platform credential, a mobile passkey or a hardware key | [Setup and recovery guides](guides.html) |
| Investigating what a session and a registration inventory actually show | [Sign-in checker](checker.html) |
| Running the live advisor locally in your own tenant | [Server setup and API contract](server/README.md) |
| Preparing a test deployment from a separate workstation | [Run on Azure](azure.html) and the [copyable operator runbook](azure/README.md) |
| Choosing an edge tier or restricting a Standard origin | [Azure Front Door Standard and Premium](front-door.html) |

## Host it

For a static host, extract the static ZIP into the HTTPS document root. To generate it from source, run `bash tools/package-static.sh`. The package contains only the public guide files and keeps the checker in sample mode.

For live account results, use the .NET 10 server. It validates a single-tenant Microsoft sign-in and can read the user's own authentication method inventory. The optional step-up checks an authentication context configured by the operator. The checker cannot determine tenant-wide migration coverage. Use Entra reporting and Conditional Access policy results for rollout decisions.

For the original single-app B1 design, transfer this source ZIP to the deployment workstation. Use the App Service runbook to build the **deployment ZIP** there. The source archive and the deployment archive have different layouts. The Azure template uses managed identity federation for the app credential. It supports the built-in App Service hostname and managed TLS for custom hostnames. The optional edge template provisions either a restricted public-origin Standard topology (with the companion app settings) or a Premium Private Link origin. Read the tier guide before selecting parameters.

## Project layout

- Root HTML files are the editable pages. There is no frontend build step.
- `assets/` contains the responsive styles, checker script, local font and original generated illustrations and the public method profile.
- `server/` contains the ASP.NET Core live adapter, locked NuGet dependencies and its self-test.
- `azure/main.bicep` provisions the App Service pilot. `azure/front-door.bicep` adds an optional edge. `azure/package.sh` creates a deployable artifact.
- [Artwork notes](ARTWORK.md) describe how the editorial images were made.

## License

The project's original code, text and artwork are provided under the [MIT License](LICENSE), to the extent rights can be granted. Manrope is distributed under its [SIL Open Font License](assets/fonts/OFL.txt). External documentation, linked services, product names and brand marks belong to their respective owners. The project includes no third-party product screenshots.
