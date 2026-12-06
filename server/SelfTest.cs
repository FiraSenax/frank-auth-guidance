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
        var tenant = Guid.NewGuid();
        var pilot = Guid.NewGuid();
        var user = Principal(new Claim("tid",tenant.ToString()), new Claim("oid",pilot.ToString()));
        Expect(Readiness.IsPilot(user,tenant,pilot),"Pilot matches");
        Expect(!Readiness.IsPilot(user,Guid.NewGuid(),pilot),"Wrong tenant");
        Expect(!Readiness.IsPilot(user,tenant,Guid.NewGuid()),"Wrong user");
        Expect(!Readiness.IsPilot(Principal(new Claim("tid",tenant.ToString())),tenant,pilot),"Missing user");
        Expect(!Readiness.IsPilot(user,Guid.Empty,Guid.Empty),"Empty configuration");
        Expect(Readiness.PairSession("guide").Status == "signed-in","Sign-in for guide");
        Expect(Readiness.PairSession("proof").Status == "target-reached","Sign-in alone does not confirm policy");
        const string modelId="fa2b99dc-9e39-4257-8f92-4a30d23c4118";
        const string fido="#microsoft.graph.fido2AuthenticationMethod";
        var spec=MethodProfile.Default with { Target="securityKeys",VisibleMethods=["key"],AllowedModels=[modelId] };
        var catalog=new Dictionary<string,string>{{modelId,"YubiKey"}};
        spec.Validate(catalog);
        Expect(spec.Assess(fido,true,modelId,"attested")=="candidate","Approved and attested");
        Expect(spec.Assess(fido,true,modelId.ToUpperInvariant(),"attested")=="candidate","Case normalisation");
        Expect(spec.Assess(fido,true,modelId,"notAttested")=="unknown","Missing attestation");
        Expect(spec.Assess(fido,true,modelId,null)=="unknown","Missing attestation field");
        Expect(spec.Assess(fido,true,null,"attested")=="unknown","Missing model");
        Expect(spec.Assess(fido,true,Guid.Empty.ToString(),"attested")=="unknown","Unknown AAGUID");
        Expect(spec.Assess(fido,true,Guid.NewGuid().ToString(),"attested")=="outside","Other model");
        Expect(spec.Assess("#microsoft.graph.windowsHelloForBusinessAuthenticationMethod",true,modelId,"attested")=="outside","WHfB outside hardware profile");
        Expect(spec.Assess(fido,true,"90a3ccdf-635c-4729-a248-9b709135078f","attested")=="outside","Phone passkey");
        using var mixed=JsonDocument.Parse("""
          {"value":[{"@odata.type":"#microsoft.graph.windowsHelloForBusinessAuthenticationMethod","displayName":"do-not-return"},
                    {"@odata.type":"#microsoft.graph.fido2AuthenticationMethod"},
                    {"@odata.type":"#microsoft.graph.fido2AuthenticationMethod","aaGuid":"fa2b99dc-9e39-4257-8f92-4a30d23c4118","attestationLevel":"attested"}]}
          """);
        var filtered=Readiness.Summarize(mixed.RootElement,spec);
        Expect(filtered.HiddenCount==1 && !JsonSerializer.Serialize(filtered).Contains("do-not-return"),"Hide fields before serialisation");
        Expect(filtered.Methods.Single(g=>g.Fit=="unknown").Count==1 && filtered.Methods.Single(g=>g.Fit=="candidate").Count==1,"Keep candidate and unknown separate");
        Expect(Readiness.Summarize(mixed.RootElement,MethodProfile.Default with{VisibleMethods=["windows"]}).HiddenCount==2,"Display filter");
        var mapped=Principal(new Claim("http://schemas.microsoft.com/identity/claims/tenantid",tenant.ToString()),new Claim("http://schemas.microsoft.com/identity/claims/objectidentifier",pilot.ToString()));
        Expect(Readiness.IsPilot(mapped,tenant,pilot),"Mapped claims");
        var invalidProfiles=new[] {spec with{AllowedModels=[]},spec with{AllowedModels=[Guid.NewGuid().ToString()]},
            spec with{AllowedModels=[modelId,modelId]},spec with{VisibleMethods=["windows","key"]},spec with{Version=0},
            spec with{Target="other"},MethodProfile.Default with{VisibleMethods=[]},MethodProfile.Default with{VisibleMethods=["unknown"]},
            MethodProfile.Default with{AllowedModels=[modelId]}};
        foreach(var invalid in invalidProfiles) {
            try {invalid.Validate(catalog); throw new InvalidOperationException("Invalid profile was accepted.");}
            catch (InvalidDataException) {}
        }
        Expect(inventory.Methods.Single(m=>m.Kind=="phone").Assurance=="pra","Authenticator passkey");
        Expect(inventory.Methods.Single(m=>m.Name=="Microsoft Authenticator app registration").Assurance=="nonPra","App alone");
        Expect(inventory.Methods.Single(m=>m.Name=="Other registration") is {Assurance:"unknown",Fit:"unknown"},"Unknown method");
        Expect(filtered.Excluded!.Single() is {Assurance:"pra",Fit:"outside"},"Hidden Hello remains PRA");
        var weak=Read("""{"value":[{"@odata.type":"#microsoft.graph.phoneAuthenticationMethod","phoneNumber":"do-not-return"},{"@odata.type":"#microsoft.graph.emailAuthenticationMethod","emailAddress":"do-not-return"},{"@odata.type":"#microsoft.graph.temporaryAccessPassAuthenticationMethod","temporaryAccessPass":"do-not-return"}]}""");
        Expect(weak.Methods.Count(m=>m.Assurance=="recovery")==2 && weak.Methods.Count(m=>m.Assurance=="nonPra")==1,"Phone and recovery");
        Expect(!JsonSerializer.Serialize(weak).Contains("do-not-return"),"No contacts or pass values");
        Console.WriteLine("Passed readiness and profile checks.");
    }
}
