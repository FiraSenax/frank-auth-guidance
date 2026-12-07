# Images and architecture diagrams

[Open the gallery in English](https://frank-authguidance.azurewebsites.net/assets/visuals/index.html) · [Deutsche Bildergalerie](https://frank-authguidance.azurewebsites.net/assets/visuals/de.html) · [Download the complete image pack](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.3.0/authguidance-visuals.zip)

## Four illustrated setup guides

| Guide | Photograph | Method sheet | Methodenkarte |
| --- | --- | --- | --- |
| Windows Hello for Business | [WebP](../../assets/methods/windows.webp) | [English SVG](../../assets/method-cards/windows-en.svg) | [Deutsch SVG](../../assets/method-cards/windows-de.svg) |
| Platform SSO on macOS with Secure Enclave | [WebP](../../assets/methods/mac.webp) | [English SVG](../../assets/method-cards/mac-en.svg) | [Deutsch SVG](../../assets/method-cards/mac-de.svg) |
| Mobile passkey in Microsoft Authenticator | [WebP](../../assets/methods/phone.webp) | [English SVG](../../assets/method-cards/phone-en.svg) | [Deutsch SVG](../../assets/method-cards/phone-de.svg) |
| FIDO2 security key | [WebP](../../assets/methods/key.webp) | [English SVG](../../assets/method-cards/key-en.svg) | [Deutsch SVG](../../assets/method-cards/key-de.svg) |

The two [overview sheets](../../assets/visuals/) put all four methods on one page. The signed-in checker only illustrates a generic FIDO2 registration with a physical key when the hardware profile reports a candidate for its verified model selection. Unknown records have no picture. The art library covers seven further records for ordinary sign-in, setup or recovery. The [catalog](../../assets/visuals/catalog.json) gives the Graph record label and a description in each language.

## Two views of the same pilot

- [Sign-in and Conditional Access · EN](../../assets/architecture/access-en.svg) / [DE](../../assets/architecture/access-de.svg). Read each lane from the assigned user to Entra’s policy decision and the app’s signed-in view. A calls Microsoft Graph with the delegated own-user permission. B has no inventory access. A user can open B from A for a separate sign-in. These are logical steps. OIDC includes browser redirects and a server-side code exchange.
- [Azure App Service and identity federation · EN](../../assets/architecture/azure-en.svg) / [DE](../../assets/architecture/azure-de.svg). Both sites share a Linux Free F1 plan in West Europe. Each site has its own user-assigned managed identity. Each registration in the tenant trusts only the corresponding identity as a client credential. The generated blue and violet studio model is an editorial illustration.

The separate hardware-only profile is an example. The diagram of B depicts the built-in phishing-resistant MFA strength in the live pilot. The only enforcement shown comes from the two enabled standalone policies. The comparison plan contains two report-only rules. The images reveal no account registrations, private deployment identifiers or actual sign-in events.

**Implementation and references.** [Hosting template](../../azure/pilot.bicep) · [Registration and configuration checks](../../azure/Configure-Pair.ps1) · [Report-only plan](../../azure/Compare-Plan.ps1) · [Microsoft Graph method inventory](https://learn.microsoft.com/en-us/graph/api/authentication-list-methods?view=graph-rest-1.0) · [Microsoft Entra authentication strengths](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-strengths) · [Federated credentials](https://learn.microsoft.com/en-us/entra/msidweb/authentication/certificateless)

## F1, Medium Security and Best Security

[English comparison](https://frank-authguidance.azurewebsites.net/assets/visuals/hosting-en.html) · [Deutscher Architekturvergleich](https://frank-authguidance.azurewebsites.net/assets/visuals/hosting-de.html). Only the free F1 profile is deployed. The two proposals keep the same applications and sign-in policies. Medium uses a restricted public origin, Front Door Standard and one B1 worker. Best uses Front Door Premium with managed WAF, Private Link on each origin, disabled public ingress and a zone-redundant Premium v3 plan. It requires a private SCM path and shared per-app state before adding workers. All three are single-region designs. Separate diagrams and a comparison poster are in the full image pack.

## Reuse and build

The release ZIP contains the original PNG illustrations, optimized WebP images, both language editions of each diagram and method sheet as self-contained SVGs, and matching large PNGs. The local gallery runs by opening its HTML file. The published guide and code links need internet access. Include the supplied MIT license when sharing the assets. The unbranded, AI-generated method images are illustrative. Any depicted interface is fictional. Product names belong to their owners.

Run the drawing scripts and the gallery generator from the repository root with Python 3. They use the standard library and avoid external fonts or image services. Each method SVG embeds its own WebP for portability. The hosted gallery opens raster previews that work with the pilot’s same-origin image policy. Choose the SVG download for the editable file.

```sh
python3 tools/draw-architecture.py
python3 tools/draw-cloud-architecture.py
python3 tools/draw-hosting-options.py
python3 tools/draw-method-cards.py
python3 tools/draw-method-index.py
python3 tools/build-visual-gallery.py
```

[Generation prompts for every new photograph](PROMPTS.md) · [MIT License](../../LICENSE)

To create the large PNG exports, use `node tools/render-visuals.cjs <render-directory>` with Playwright, Chrome and the WebP encoder (`cwebp`) installed. To rebuild the four image packs, extract the `originals/` directory from the complete release, run `bash azure/package.sh`, then use `python3 tools/package-visuals.py <originals-directory> <render-directory> build/auth-guidance-app.zip <output-directory>`. The full pack includes the new photographs in `originals/rollout/`. If you keep those seven PNGs elsewhere, add `--rollout-originals <directory>`. The smaller [four-method pack](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.3.0/authguidance-methods.zip) is convenient for presentations. Each ZIP includes a SHA-256 manifest.


## Rollout photography and previous editions

The gallery retains the original USB, glass studio, prism and method editions. Seven additional images illustrate the rollout rehearsal and the vault recovery chain. [Originals and optimized images](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.3.0/authguidance-rollout-images.zip) · [Prompts](ROLLOUT-PROMPTS.md).

## Architecture diagrams with Microsoft service icons

Explore the sign-in flow, the live F1 pilot, the sanitized original rebuild, the Medium and Best designs and their comparison. Each view is available in English and German. The standalone architecture download includes twelve editable SVGs, twelve 3200 × 2000 PNGs, twelve web previews and the rights notice for Microsoft's icons.

[English diagrams](https://frank-authguidance.azurewebsites.net/assets/visuals/architecture-en.html) · [Deutsche Diagramme](https://frank-authguidance.azurewebsites.net/assets/visuals/architecture-de.html) · [Download architecture diagrams](https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.3.0/authguidance-architecture.zip) · [Official icon sources](../../tools/architecture-icons/NOTICE.md)

Rebuild the SVGs and gallery pages with `python3 tools/draw-cloud-architecture.py`. Use `node tools/render-visuals.cjs <render-directory> blueprints` for the PNG and WebP exports. The local icon inputs are pinned by digest.
