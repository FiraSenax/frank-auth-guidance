using System.Globalization;
using System.Net.Http.Headers;
using System.Text.Json.Serialization;
using System.Security.Claims;
using System.Text.Json;
using Microsoft.AspNetCore.Authentication.OpenIdConnect;
using Microsoft.Identity.Client;
using Microsoft.Identity.Web;

public record Credential(
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] string? Label,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] string? Model,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] string? Registered);
public record MethodGroup(string Name, string Kind, bool Resistant, int Count, Credential[] Credentials, string Fit)
{
    public string Assurance => Resistant ? "pra" : Name switch {
        "Other registration" => "unknown",
        "Recovery email" or "Temporary Access Pass" => "recovery",
        _ => "nonPra"
    };
}
public record SessionEvidence(string Status, string Detail,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] string? ActivationUrl = null);
public record Inventory(string Status, MethodGroup[] Methods, int HiddenCount = 0, MethodGroup[]? Excluded = null, string? Issue = null)
{
    public static Inventory Unavailable => new("unavailable", []);
}

public static class Readiness
{
    public const string Scope = "https://graph.microsoft.com/UserAuthenticationMethod.Read";

    public static bool IsPilot(ClaimsPrincipal? user, Guid tenant, Guid pilot) =>
        tenant != Guid.Empty && pilot != Guid.Empty &&
        Guid.TryParse(user?.GetTenantId(), out var t) && t == tenant &&
        Guid.TryParse(user?.GetObjectId(), out var u) && u == pilot;

    public static SessionEvidence PairSession(string role) => role switch
    {
        "guide" => new("signed-in", "Entra issued an ID token for the guide. Open the second app to test access to its protected resource."),
        "proof" => new("target-reached", "Entra issued an ID token for the test app. An operator can verify the applied policy in the matching sign-in event. An earlier authentication may have satisfied the requirement."),
        _ => throw new ArgumentOutOfRangeException(nameof(role))
    };

    // OIDC middleware validates the ID token and protects the subsequent session cookie.
    public static SessionEvidence Session(ClaimsPrincipal user, string? contextId, string? activationUrl = null)
    {
        if (contextId is not null && ClaimValues(user, "acrs").Contains(contextId))
            return new("confirmed", "Entra reported the authentication context your administrator mapped to phishing-resistant MFA. A previous sign-in can satisfy this check.", activationUrl);

        var methods = ClaimValues(user, "amr");
        string detail = methods.Contains("fido") ? "Entra reported a passkey or FIDO2 method."
            : methods.Contains("hwk") ? "Entra reported a hardware-backed credential."
            : methods.Contains("mfa") ? "Entra reported MFA. The exact method is unspecified."
            : "Entra did not identify a phishing-resistant method in the available session evidence.";
        return new("unconfirmed", detail + " The phishing-resistant authentication context is unconfirmed.");
    }

    private static HashSet<string> ClaimValues(ClaimsPrincipal user, string type)
    {
        var values = new HashSet<string>(StringComparer.Ordinal);
        foreach (var claim in user.FindAll(type))
        {
            if (!claim.Value.StartsWith('['))
            {
                values.Add(claim.Value);
                continue;
            }
            try
            {
                using var array = JsonDocument.Parse(claim.Value);
                foreach (var item in array.RootElement.EnumerateArray())
                    if (item.ValueKind == JsonValueKind.String) values.Add(item.GetString()!);
            }
            catch (JsonException) { /* An unreadable claim contributes no evidence. */ }
        }
        return values;
    }

    public static async Task<Inventory> ReadInventory(HttpClient client, ITokenAcquisition tokenService,
        ClaimsPrincipal user, CancellationToken cancellation, MethodProfile profile)
    {
        try
        {
            var token = await tokenService.GetAccessTokenForUserAsync([Scope], authenticationScheme: OpenIdConnectDefaults.AuthenticationScheme, user: user);
            using var request = new HttpRequestMessage(HttpMethod.Get, "https://graph.microsoft.com/v1.0/me/authentication/methods");
            request.Headers.Authorization = new AuthenticationHeaderValue("Bearer", token);
            using var response = await client.SendAsync(request, cancellation);
            if (!response.IsSuccessStatusCode) return Inventory.Unavailable with { Issue = "Graph " + (int)response.StatusCode };
            using var json = JsonDocument.Parse(await response.Content.ReadAsByteArrayAsync(cancellation));
            return Summarize(json.RootElement, profile);
        }
        catch (Exception ex) when (ex is HttpRequestException or JsonException or MsalException
            or MicrosoftIdentityWebChallengeUserException or InvalidOperationException or ArgumentException || ex is OperationCanceledException && !cancellation.IsCancellationRequested)
        {
            return Inventory.Unavailable with { Issue = ex switch {
                MicrosoftIdentityWebChallengeUserException or MsalUiRequiredException => "SignInRequired",
                HttpRequestException or OperationCanceledException => "Connection",
                JsonException => "ResponseFormat",
                _ => "TokenAcquisition"
            }};
        }
    }

    public static Inventory Summarize(JsonElement root, MethodProfile? profile = null)
    {
        if (root.ValueKind != JsonValueKind.Object || root.TryGetProperty("@odata.nextLink", out _)
            || !root.TryGetProperty("value", out var items) || items.ValueKind != JsonValueKind.Array)
            return Inventory.Unavailable;

        profile ??= MethodProfile.Default;
        int hiddenCount=0;
        var excluded = new Dictionary<(string Name, string Kind, bool Resistant, string Fit), int>();
        var groups = new Dictionary<(string Name, string Kind, bool Resistant, string Fit), List<Credential?>>();
        foreach (var item in items.EnumerateArray())
        {
            if (item.ValueKind != JsonValueKind.Object || Field(item, "@odata.type") is not string type)
                return Inventory.Unavailable;
            var details = Classify(type, item);
            var fit = details.Name == "Other registration" ? "unknown" : profile.Assess(type, details.Resistant, Field(item,"aaGuid"), Field(item,"attestationLevel"));
            var group=(details.Name, details.Kind, details.Resistant, fit);
            if (details.Resistant && (!profile.VisibleMethods.Contains(details.Kind) || (profile.KeysOnly && fit=="outside")))
            {
                excluded[group] = excluded.GetValueOrDefault(group) + 1;
                hiddenCount++;
                continue;
            }
            if (!groups.TryGetValue(group, out var entries)) groups[group] = entries = [];
            entries.Add(group.Resistant ? Describe(item) : null);
        }
        return new Inventory("available", groups.Select(g => new MethodGroup(g.Key.Name, g.Key.Kind, g.Key.Resistant, g.Value.Count, g.Value.OfType<Credential>().ToArray(),g.Key.Fit))
            .OrderByDescending(g => g.Resistant).ThenBy(g => g.Name, StringComparer.Ordinal).ToArray(),hiddenCount,
            excluded.Select(x=>new MethodGroup(x.Key.Name, x.Key.Kind, x.Key.Resistant, x.Value, [], x.Key.Fit)).ToArray());
    }

    private static Credential Describe(JsonElement item)
    {
        static string? Label(string? text)
        {
            if (string.IsNullOrWhiteSpace(text)) return null;
            var clean = new string(text.Where(c => !char.IsControl(c) && char.GetUnicodeCategory(c) != UnicodeCategory.Format)
                .Take(100).ToArray()).Trim();
            return clean.Length == 0 ? null : clean;
        }
        var dateText = Field(item, "createdDateTime") ?? Field(item, "creationDateTime");
        var date = DateTimeOffset.TryParse(dateText, CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal, out var registered)
            ? registered.UtcDateTime.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture) : null;
        return new(Label(Field(item, "displayName")), Label(Field(item, "model")), date);
    }

    private static string? Field(JsonElement item, string field) =>
        item.TryGetProperty(field, out var value) && value.ValueKind == JsonValueKind.String ? value.GetString() : null;

    private static (string Name, string Kind, bool Resistant) Classify(string type, JsonElement item) => type switch
    {
        "#microsoft.graph.windowsHelloForBusinessAuthenticationMethod" => ("Windows Hello for Business", "windows", true),
        "#microsoft.graph.platformCredentialAuthenticationMethod" when
            string.Equals(Field(item, "platform"), "macOS", StringComparison.OrdinalIgnoreCase) => ("macOS platform credential", "mac", true),
        "#microsoft.graph.fido2AuthenticationMethod" when Field(item, "aaGuid")?.ToLowerInvariant() is
            "de1e552d-db1d-4423-a619-566b625cdc84" or "90a3ccdf-635c-4729-a248-9b709135078f" => ("Microsoft Authenticator passkey", "phone", true),
        "#microsoft.graph.fido2AuthenticationMethod" => ("Passkey or FIDO2 security key", "key", true),
        "#microsoft.graph.microsoftAuthenticatorAuthenticationMethod" => ("Microsoft Authenticator app registration", "other", false),
        "#microsoft.graph.passwordAuthenticationMethod" => ("Password", "other", false),
        "#microsoft.graph.phoneAuthenticationMethod" => ("Phone verification", "other", false),
        "#microsoft.graph.softwareOathAuthenticationMethod" => ("Software one-time code", "other", false),
        "#microsoft.graph.hardwareOathAuthenticationMethod" => ("Hardware one-time code", "other", false),
        "#microsoft.graph.emailAuthenticationMethod" => ("Recovery email", "other", false),
        "#microsoft.graph.temporaryAccessPassAuthenticationMethod" => ("Temporary Access Pass", "other", false),
        _ => ("Other registration", "other", false)
    };
}
