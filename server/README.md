# Self-host the Entra sign-in checker

The adapter serves the guide, signs people in to one Microsoft Entra workforce tenant and reads their own registered methods. A separate, optional authentication context enables the phishing-resistant sign-in check. Static hosting and the local self-assessment work independently of the adapter.

## Run locally

Install the .NET 10 SDK. From the extracted project's `server` directory, restore the locked packages and run the local checks. The default configuration serves the guide with live sign-in disabled.

```sh
dotnet restore --locked-mode
dotnet run --no-restore -- --self-test
dotnet run --no-restore --urls http://localhost:5050
```

Open [the local guide](http://localhost:5050). Stop the process before switching to live mode.

## Connect a tenant

1. Register a single-tenant **Web** application in Microsoft Entra. For local use, add `https://localhost:5051/signin-oidc` and `https://localhost:5051/signout-callback-oidc` as redirect URIs. The application uses the authorization code flow with PKCE. For deployment, use the public HTTPS origin in both URIs. [Register a web application](https://learn.microsoft.com/en-us/entra/identity-platform/quickstart-register-app)
2. For the inventory, enable the Microsoft Graph **delegated** permission `UserAuthenticationMethod.Read` and arrange consent in the tenant. Remove unneeded Graph permissions from this registration. The adapter only requests the signed-in user's methods. To operate as a session-only checker, set `Guidance__ReadMethods=false` and omit the Graph permission. [Microsoft Graph permissions for reading your own methods](https://learn.microsoft.com/en-us/graph/api/authentication-list-methods?view=graph-rest-1.0)
3. Configure a confidential client credential. For local testing, keep the short-lived secret value in the process environment. The Azure deployment uses a federated managed identity. [Azure deployment instructions](../azure/README.md)
4. For local HTTPS, run `dotnet dev-certs https --trust`. From a shell with the environment settings below, run `dotnet run --no-restore --urls https://localhost:5051` and open [the checker](https://localhost:5051/checker.html). Local secrets belong in your own shell or secret store.

| Setting | Value |
| --- | --- |
| `Guidance__Live` | `true` enables the Entra integration. |
| `AzureAd__TenantId` | Your directory's GUID. |
| `AzureAd__ClientId` | Your web registration's application GUID. |
| `AzureAd__ClientSecret` | Local confidential client secret, or configure the Microsoft.Identity.Web `AzureAd__ClientCredentials` collection. |
| `Guidance__ReadMethods` | Defaults to `true`. |
| `Guidance__PhishingResistantContext` | Optional published context ID from `c1` through `c99`, after the policy verification described below. |
| `Guidance__ActivationUrl` | Optional HTTPS destination for a tenant-managed opt-in request. A confirmed session receives the link. |
| `Guidance__SiteRoot` | Optional directory containing public HTML and `assets/`. Defaults to the parent of the server content directory. |
| `AllowedHosts` | Defaults to loopback hosts. Set to the deployment's expected hostnames, separated by semicolons. |
| `Guidance__AppServiceOrigin` | Optional canonical public HTTPS origin on Azure App Service. Enable **HTTPS Only** at App Service. The adapter uses the configured host and scheme for redirects and cookies and ignores forwarding headers. |

### Enable and verify the authentication context

An Entra administrator publishes a context and targets it with an **enabled** Conditional Access policy requiring the built-in **Phishing-resistant MFA** authentication strength. Validate the applicable audience, policy exclusions, licensing and sign-in logs for a test user. Confirm that a session using an ordinary MFA method needs an appropriate step-up before Entra satisfies the context. Entra can issue a context claim when the targeted policy is absent or excludes the user. Configure the context ID in this adapter only after validating the policy for its entire audience. Clear the setting if that coverage changes. [Authentication contexts and expected issuance](https://learn.microsoft.com/en-us/entra/identity-platform/developer-guide-conditional-access-authentication-context) · [Authentication strengths](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-strengths)

The check asks for an essential `acrs` claim in an ID token. The server verifies the token through Microsoft.Identity.Web and requires an exact match for the configured context. Entra can satisfy the context from an existing session. Optional `amr` evidence refines the explanation when available. Generic MFA and registrations alone leave the check unconfirmed. The `ActivationUrl` is a navigation aid. The target service owns authorization for the request. [Microsoft's ID-token claims challenge example](https://learn.microsoft.com/en-us/samples/azure-samples/ms-identity-msal-java-samples/java-servlet-webapp-authentication/) · [Optional claims reference](https://learn.microsoft.com/en-us/entra/identity-platform/optional-claims-reference)

## Browser contract

| Route | Result |
| --- | --- |
| `GET /api/config` | Returns `{ "live": true, "checkAvailable": true }` for a configured integration with a context. The flags can also be false. |
| `GET /login` | Starts Entra sign-in and returns to `/checker.html`. |
| `GET /login?check=1` | Requests the configured context and returns to the checker. |
| `GET /api/readiness` | Returns 401 for anonymous callers. For a signed-in user, returns the session assessment and their method inventory. |
| `GET /logout` | Shows a confirmation form. Its protected POST signs the user out. |

An illustrative response for a **signed-in** user follows.

```json
{
  "session": {
    "status": "unconfirmed",
    "detail": "Entra reported MFA. The exact method is unspecified. The phishing-resistant authentication context is unconfirmed."
  },
  "inventory": {
    "status": "available",
    "methods": [
      {
        "name": "Passkey or FIDO2 security key",
        "kind": "key",
        "resistant": true,
        "count": 1,
        "credentials": [{ "label": "Spare key", "model": "Security key", "registered": "2026-03-01" }]
      }
    ]
  }
}
```

`session.status` is `confirmed` or `unconfirmed`. A confirmed result can include the configured `activationUrl`. The available method kinds are `windows`, `mac`, `phone`, `key` and `other`. A generic FIDO2 registration may correspond to a hardware key or another passkey. For a resistant registration, each credential can include a user-assigned label, model and UTC registration date when Graph provides them. A false `resistant` flag means the record alone does not establish a phishing-resistant credential. Recovery methods return counts only. Graph's method list covers a subset of authentication methods. A failed, disabled or incomplete inventory produces `{ "status": "unavailable", "methods": [] }`. [Graph method coverage](https://learn.microsoft.com/en-us/graph/api/authentication-list-methods?view=graph-rest-1.0) · [Authenticator passkey model identifiers](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-enable-authenticator-passkey)

The supplied adapter uses one server process. Its server-side token cache and session-protection keys live in memory. Restarting it ends existing sessions. Sessions expire after 20 minutes. The browser receives a secure, HTTP-only host cookie, and responses use `Cache-Control: no-store`. Keep HTTP body or token logging disabled. The public file routes serve the guide pages, public documentation and assets. Keep credentials outside the public directory.

## Check a configured deployment

Open the checker in a private browser, sign in with a test account, and compare the method groups with that account's Security info. Run the separate context check, inspect the matching Entra sign-in event and applicable policy, then sign out. A fresh request to `/api/readiness` should return HTTP 401. Open the guide again with live mode disabled to confirm the offline experience.

## Paired deployment

See the [paired pilot](../azure/PILOT.md) for resource-specific enforcement. The context flow above belongs to standalone mode. In a pair the status is `signed-in` (A) or `target-reached` (B). Only A reads `GET /v1.0/me/authentication/methods` via delegated `UserAuthenticationMethod.Read`. B uses `not-requested` for the inventory. The app returns the UTC opening time and request reference for review by a separate operator. The method record has `assurance` (pra, nonPra, recovery, unknown) and `fit` (candidate, outside, unknown). A phishing-resistant method can be outside a restricted target. A collapsed list called `excluded` retains family and counts for explanations without personal labels, model text or registration dates. The paired checker is available in English and German via `?lang=de`.
