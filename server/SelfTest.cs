using System.Security.Claims;
using System.Text.Json;

internal static class SelfTest
{
    public static void Run()
    {
        static void Expect(bool condition, string message)
        {
            if (!condition) throw new InvalidOperationException(message);
        }
        static ClaimsPrincipal Principal(params Claim[] claims) => new(new ClaimsIdentity(claims, "test"));
        static Inventory Read(string json)
        {
            using var doc = JsonDocument.Parse(json);
            return Readiness.Summarize(doc.RootElement);
        }

        Expect(Readiness.Session(Principal(new Claim("acrs", "c11")), "c1").Status == "unconfirmed", "Context must match exactly.");
        Expect(Readiness.Session(Principal(new Claim("acrs", """["c3","c1"]""")), "c1").Status == "confirmed", "Array context.");
        Expect(Readiness.Session(Principal(new Claim("acrs", "c1")), null).Status == "unconfirmed", "Context must be configured.");
        Expect(Readiness.Session(Principal(new Claim("amr", "mfa")), "c1").Status == "unconfirmed", "MFA alone.");
        Expect(Readiness.Session(Principal(new Claim("acrs", "[invalid")), "c1").Status == "unconfirmed", "Malformed claim.");
        Expect(Readiness.Session(Principal(new Claim("acrs", "c11")), "c1", "https://example.org").ActivationUrl is null, "Activation requires the exact context.");
        Expect(Readiness.Session(Principal(new Claim("acrs", "c1")), "c1", "https://example.org").ActivationUrl != null, "Context unlocks the activation link.");
        var inventory = Read("""
            {"value":[{"@odata.type":"#microsoft.graph.microsoftAuthenticatorAuthenticationMethod","displayName":"contact-private"},
            {"@odata.type":"#microsoft.graph.fido2AuthenticationMethod","aaGuid":"90a3ccdf-635c-4729-a248-9b709135078f","displayName":"private-label"},
            {"@odata.type":"#microsoft.graph.fido2AuthenticationMethod","displayName":"private-label"},
            {"@odata.type":"#microsoft.graph.fido2AuthenticationMethod","id":"private-id"},
            {"@odata.type":"#microsoft.graph.platformCredentialAuthenticationMethod","platform":"macOS"},
            {"@odata.type":"#microsoft.graph.platformCredentialAuthenticationMethod","platform":"unknown"}]}
            """);
        Expect(inventory.Methods.Count(m => m.Resistant) == 3 && inventory.Methods.Single(m => m.Kind == "key").Count == 2, "Group registrations.");
        Expect(inventory.Methods.Single(m => m.Kind == "phone").Count == 1, "Distinguish app and passkey.");
        Expect(!JsonSerializer.Serialize(inventory).Contains("private-id") && !JsonSerializer.Serialize(inventory).Contains("contact-private"), "Private IDs and recovery fields.");
        Expect(Read("""{"value":[]}""").Status == "available", "Empty inventory.");
        Expect(Read("""{"value":[],"@odata.nextLink":"next"}""").Status == "unavailable", "Partial inventory.");
        Expect(Read("""{"value":[{}]}""").Status == "unavailable", "Incomplete record.");
        Console.WriteLine("Passed 13 readiness checks.");
    }
}
