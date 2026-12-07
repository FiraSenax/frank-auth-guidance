# Build your own Authguidance pilot

Start here after extracting `authguidance-build-kit.zip`. Run the commands from the `authguidance-build-kit` directory. The source includes the website, C# server, sample profiles, Azure templates and Entra configuration scripts.

| What you want to test | What to use | What you can learn |
| --- | --- | --- |
| Explain the methods or rehearse a rollout on ordinary web hosting | Static website | Compare fictional before-and-after registrations, export a method profile and walk through an evidence checklist. |
| Check a person's registrations and try a real access policy | Two Entra registrations and the .NET server, deployed twice | App A reads the signed-in user's supported methods. App B tests access under a separately targeted authentication strength. |
| Choose an edge or capacity design for a larger audience | The hosting comparison and six editable diagrams | Compare the free pilot with a filtered public origin or private origins. Size a wave and verify capacity under representative load. |

## Run the static website

Download the [ready-to-use static guide](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.5.0/authguidance-static.zip) and extract it. Open `index.html` to try the sample accounts. For the profile editor and evidence checklist, run `python3 -m http.server 8080 --bind 127.0.0.1` from that folder and open `http://127.0.0.1:8080/`. Ordinary HTTPS hosting can serve the same files.

To rebuild the ZIP from source, use Bash, Python 3, `zip` and `unzip`.

```sh
bash tools/package-static.sh
unzip -q build/authguidance-static.zip -d build/static-preview
python3 -m http.server 8080 --bind 127.0.0.1 --directory build/static-preview
```

Open `http://127.0.0.1:8080/checker.html?example&scenario=phone-signin`. Follow the link to the same fictional phone after passkey enrollment. To publish your own copy, upload the contents of `build/static-preview/` to your HTTPS document root. The static copy uses fictional accounts. The App A and App B examples stay within the guide. To test a real employee sign-in, deploy the optional pair in your own tenant using the instructions below.

## Build the live application

Install the .NET 10 SDK, Bash, `zip` and `unzip`. Run the self-test before packaging. The build script restores the dependency versions in `server/packages.lock.json`.

```sh
dotnet restore server --locked-mode
dotnet run --project server --no-restore -- --self-test
bash azure/package.sh
```

Your private deployment artifact is `build/auth-guidance-app.zip`. It contains `AuthGuidance.dll`, the .NET assembly built from `server/AuthGuidance.csproj`, its dependencies and a `public/` directory. The Linux hosts run `dotnet AuthGuidance.dll`. Visitors use a browser. Keep the deployment ZIP with your team's build outputs.

To start that exact build locally with live sign-in disabled, extract it to a fresh directory. The .NET 10 ASP.NET Core runtime is included with the SDK.

```sh
unzip -q build/auth-guidance-app.zip -d build/server-preview
(cd build/server-preview && Guidance__SiteRoot="$PWD/public" dotnet AuthGuidance.dll --urls http://127.0.0.1:5080)
```

Open `http://127.0.0.1:5080/api/config` and check that `live` is `false`. Open `http://127.0.0.1:5080/checker.html` to use the fictional examples. The operator tests run with `pwsh -NoProfile -File tests/Pair.Tests.ps1`.

## Choose a profile and connect your tenant

1. Start with `profiles/phishing-resistant.json`. The example `profiles/security-keys.json` narrows eligibility to approved FIDO2 models. Compare them in the guide's **Policy lab → Profile studio**. Save the selected JSON as `assets/method-profile.json` before provisioning and building. Display filters control what people see. The target and allowed model IDs determine what the operator must configure on B.
2. Follow `azure/PILOT.md` from the start. The F1 template provisions two sites and two managed identities. `azure/Configure-Pair.ps1` creates the corresponding app registrations, assigns the pilot user, targets the two policies and checks the configuration. The profile digest binds the build to the verified configuration. The default profile uses the built-in phishing-resistant MFA strength.
3. Deploy your private ZIP to both sites. Each uses its own app ID, callback URL, federated credential and session. A requires baseline MFA and requests delegated `UserAuthenticationMethod.Read`. B requires the target strength. It has no method inventory grant. A person who still uses Authenticator Phone Sign-in can therefore open A to find the enrollment instructions.
4. Sign in to A and B as the assigned pilot user. In B, save the request reference and UTC time. An authorized operator can check the applied policy and authentication details in the Entra sign-in log. A matching registration in A is a candidate. The sign-in to B tests the policy on that device and session.

The runbook covers verification and cleanup. `azure/Compare-Plan.ps1` optionally creates a comparison plan with two report-only rules. The two enabled standalone policies supply enforcement in this pilot. The article explains how to select evidence for privileged and FIPS-scoped use cases.

[Paired pilot runbook](https://github.com/FiraSenax/frank-auth-guidance/blob/v1.5.0/azure/PILOT.md) · [Rollout field report](https://frank.cloud/blog/two-entra-apps-passkey-rollout) · [Download the architecture diagrams](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.5.0/authguidance-architecture.zip)

## Share a build kit

From a Git checkout, `bash tools/package-source.sh` exports the committed revision into `build/authguidance-build-kit.zip`. To rebuild the static site or the server, an extracted source kit is sufficient. The release page also supplies the ready-to-host static website, four artwork packs and a SHA-256 manifest. The code is MIT-licensed. The font license and Microsoft's service icon terms accompany their respective assets.
