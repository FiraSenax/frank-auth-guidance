using System.Text.Json;
using System.Text.Json.Serialization;
using System.Security.Cryptography;

[JsonUnmappedMemberHandling(JsonUnmappedMemberHandling.Disallow)]
public sealed record MethodProfile
{
    public required int Version { get; init; }
    public required string Target { get; init; }
    public required string[] VisibleMethods { get; init; }
    [JsonPropertyName("allowedAAGUIDs")] public required string[] AllowedModels { get; init; }
    [JsonIgnore] public bool KeysOnly => Target == "securityKeys";
    private static readonly string[] Kinds = ["windows","mac","phone","key"];
    public static MethodProfile Default => new() { Version = 1, Target = "phishingResistantMfa", VisibleMethods = [..Kinds], AllowedModels = [] };

    public static (MethodProfile Profile,string Digest) Load(string path, string catalogPath)
    {
        var bytes=File.ReadAllBytes(path);
        var options=new JsonSerializerOptions {PropertyNamingPolicy=JsonNamingPolicy.CamelCase, AllowDuplicateProperties=false};
        var profile=JsonSerializer.Deserialize<MethodProfile>(bytes, options) ?? throw new InvalidDataException("Empty method profile.");
        var catalog=JsonSerializer.Deserialize<Dictionary<string,string>>(File.ReadAllBytes(catalogPath),options) ?? throw new InvalidDataException("Missing model catalog.");
        profile.Validate(catalog);
        return (profile,Convert.ToHexStringLower(SHA256.HashData(bytes)));
    }
    public void Validate(IReadOnlyDictionary<string,string> catalog)
    {
        if (Version!=1 || Target is not ("phishingResistantMfa" or "securityKeys") ||
            VisibleMethods is not { Length: > 0 } || VisibleMethods.Any(m=>!Kinds.Contains(m)) ||
            VisibleMethods.Distinct().Count()!=VisibleMethods.Length || AllowedModels==null ||
            AllowedModels.Distinct().Count()!=AllowedModels.Length ||
            AllowedModels.Any(m=>!Guid.TryParseExact(m,"D",out var id) || id==Guid.Empty || m!=id.ToString() || !catalog.TryGetValue(m,out var name) || string.IsNullOrWhiteSpace(name)) ||
            (KeysOnly ? (AllowedModels.Length==0 || !VisibleMethods.SequenceEqual(["key"])) : AllowedModels.Length!=0))
            throw new InvalidDataException("Invalid method profile. Check the target, visibility and approved model IDs.");
    }
    // An inventory candidate still needs a sign-in. AAGUID alone does not establish hardware provenance.
    public string Assess(string type, bool resistant, string? model, string? attestation)
    {
        if (!KeysOnly) return resistant ? "candidate" : "outside";
        if (type!="#microsoft.graph.fido2AuthenticationMethod") return "outside";
        if (!Guid.TryParseExact(model,"D",out var id) || id==Guid.Empty) return "unknown";
        if (!AllowedModels.Contains(id.ToString())) return "outside";
        return attestation == "attested" ? "candidate" : "unknown";
    }
}
