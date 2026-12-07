# Authguidance by frank.cloud

[English field report](https://frank.cloud/blog/two-entra-apps-passkey-rollout) · [Try the older Phone Sign-in case](https://frank-authguidance.azurewebsites.net/checker.html?example&scenario=phone-signin) · [Static webspace ZIP](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.4.0/authguidance-static.zip)

## Build your own guide

[Download the source build kit](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.4.0/authguidance-build-kit.zip) · [Follow the build instructions](BUILD.md)

Extract the kit to build either a plain website or the two-app live pilot. The static build runs on ordinary HTTPS hosting. For live Entra sign-in, compile the .NET server locally and deploy the same build to two hosts with separate identities and access policies. The kit includes both sample method profiles, Bicep, the Entra setup scripts and their tests.

### Where to run it

For ordinary HTTPS hosting, upload the contents of the static ZIP. Build it locally with `bash tools/package-static.sh`. The static copy explicitly uses fictional data, including on hosts with a single-page fallback. It also offers links to the two separately hosted pilot apps. No client secret, signed-in session or server runtime is needed for the static guide.

For live account results, use the .NET adapter and the two Entra app registrations. The frank.cloud F1 deployment federates a different managed identity into each registration. On a conventional server, keep a confidential backend’s secret or certificate private key in the server’s protected credential store outside the web root. The registration’s client ID can be public.

The [hosting comparison](https://frank-authguidance.azurewebsites.net/assets/visuals/hosting-en.html) covers plain webspace, the live F1 pilot, the Medium and Best reference designs and a wave-size calculator. [Example evidence profiles](assets/readiness-profiles.json) configure manual workforce, privileged and FIPS readiness reviews. Use [the policy lab](https://frank-authguidance.azurewebsites.net/compare.html?review=fips#critical) to try them. Entra authentication strengths and the deployed method profile control the live access test.

An open-source field guide for teams migrating a Microsoft Entra organization to phishing-resistant authentication. The playbook helps a rollout owner plan waves and decide when to enforce. The setup guides and optional sign-in checker help the people in each wave enroll, test and recover.

## Try the paired pilot

[Open the field guide](https://frank-authguidance.azurewebsites.net/) · [Explore the policy lab and profile editor](https://frank-authguidance.azurewebsites.net/compare.html#profiles) · [Read the field report](https://frank.cloud/blog/two-entra-apps-passkey-rollout)

![The guide with separate readiness and sign-in checks](docs/portal.webp)

The public pages and fictional examples are open to everyone. Personal sign-in is limited to the assigned pilot account. Use the [two-app Free F1 runbook](azure/PILOT.md) to provision your own isolated pair. App A reviews a signed-in user’s supported methods under an MFA baseline. App B receives a separate ID token under its own strength requirement. A preview plan mirrors the two policies in report-only mode. Nothing in the browser edits a tenant policy.

The [default profile](profiles/phishing-resistant.json) matches the built-in phishing-resistant MFA strength. The [security key example](profiles/security-keys.json) pairs the checker with a custom strength limited to explicitly listed FIDO2 models. The [profile editor](compare.html#profiles) exports JSON for use by the operator. Review registration attestation separately. Read the runbook before provisioning. The F1 pilot leaves the tenant’s authentication method settings untouched.

## Visual guide

The [six architecture diagrams](https://frank-authguidance.azurewebsites.net/assets/visuals/architecture-en.html) use official Microsoft service icons. The source reconstruction shows Front Door Standard with filtered public App Service origins, a shared P1v3 plan scaling from one to three workers, and private endpoints for Blob Storage and Key Vault. The F1 pilot and the Medium and Best reference designs have separate diagrams. [Download SVG, PNG and WebP diagrams](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.4.0/authguidance-architecture.zip) · [Microsoft icon terms](tools/architecture-icons/NOTICE.md).

Explore the [illustrated gallery](https://frank-authguidance.azurewebsites.net/assets/visuals/index.html). Four method sheets explain Windows Hello for Business, macOS Platform SSO with Secure Enclave, the mobile passkey and a FIDO2 security key. Two architecture diagrams show the sign-in flow and the Azure hosting resources. [Download the image pack](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.4.0/authguidance-visuals.zip) for editable SVG diagrams and large PNGs. The [artwork index](docs/visuals/README.md) includes licensing, offline assets and generation prompts.

## What can my method do?

[Try the fictional account in English](https://frank-authguidance.azurewebsites.net/checker.html?example) · [Compare a hardware profile](https://frank-authguidance.azurewebsites.net/checker.html?example&scenario=hardware)

The first app uses delegated `UserAuthenticationMethod.Read` on Microsoft Graph. Each supported registration gets a plain-language explanation and a separate assessment against the target. For example, an Authenticator passkey resists phishing and a push approval can be relayed. A missing or unfamiliar method stays unassessed. The second app makes its own sign-in request. See [Microsoft’s API reference](https://learn.microsoft.com/en-us/graph/api/authentication-list-methods?view=graph-rest-1.0) and [method combinations](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-strengths).

## Start with the guide

Unzip the project and open [index.html](index.html) in a browser. The pages, font, artwork and fictional checker examples work offline. Public reference links and the optional Microsoft sign-in flow require connectivity.

| If you are… | Start here |
| --- | --- |
| Planning a pilot or deciding whether a cohort can move to enforcement | [Organization migration playbook](migration.html) |
| Helping someone register Windows Hello, a Mac platform credential, a mobile passkey or a hardware key | [Setup and recovery guides](guides.html) |
| Investigating what a session and a registration inventory actually show | [Sign-in checker](checker.html) |
| Running the live advisor locally in your own tenant | [Server setup and API contract](server/README.md) |
| Preparing a test deployment from a separate workstation | [Run on Azure](azure.html) and the [copyable operator runbook](azure/README.md) |
| Choosing an edge tier or restricting a Standard origin | [Azure Front Door Standard and Premium](front-door.html) |

## Host it

For a static host, copy all seven root HTML files, the assets directory, LICENSE, ARTWORK.md, README.md, azure/README.md, azure/PILOT.md and server/README.md. Serve them at the same path. The checker uses labeled examples on a static host. Publishing the full source tree as a web root would expose operator files.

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

[Compare the three Azure hosting designs and their limitations](https://frank-authguidance.azurewebsites.net/assets/visuals/hosting-en.html)
