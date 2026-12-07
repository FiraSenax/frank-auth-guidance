using System.Security.Claims;
using System.Text.Encodings.Web;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Antiforgery;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Authentication.OpenIdConnect;
using Microsoft.AspNetCore.DataProtection;
using Microsoft.Extensions.FileProviders;
using Microsoft.Identity.Web;

if (args is ["--describe-profile", var profilePath, var catalogPath])
{
    var result=MethodProfile.Load(profilePath, catalogPath);
    Console.WriteLine(JsonSerializer.Serialize(new { profile=result.Profile, digest=result.Digest }, JsonSerializerOptions.Web));
    return;
}
if (args.Contains("--self-test"))
{
    SelfTest.Run();
    return;
}

var builder = WebApplication.CreateBuilder(args);
var config = builder.Configuration;
var live = config.GetValue<bool>("Guidance:Live");
var role = config["Guidance:Role"] ?? "standalone";
if (role is not ("standalone" or "guide" or "proof"))
    throw new InvalidOperationException("Unknown Guidance:Role.");
var paired = role != "standalone";
var peerOrigin = OptionalHttpsUrl(config["Guidance:PeerOrigin"], "PeerOrigin");
var peer = peerOrigin?.GetLeftPart(UriPartial.Authority);
var pilotValid = Guid.TryParse(config["Guidance:PilotObjectId"], out var pilot) && pilot != Guid.Empty;
var readMethods = role != "proof" && config.GetValue("Guidance:ReadMethods", true);
var contextId = config["Guidance:PhishingResistantContext"];
if (string.IsNullOrWhiteSpace(contextId)) contextId = null;
if (contextId != null && !Regex.IsMatch(contextId, @"\Ac[1-9][0-9]?\z"))
    throw new InvalidOperationException("Set Guidance:PhishingResistantContext to a context from c1 to c99.");

var appServiceOrigin = OptionalHttpsUrl(config["Guidance:AppServiceOrigin"], "AppServiceOrigin");
if (appServiceOrigin is not null && (string.IsNullOrEmpty(Environment.GetEnvironmentVariable("WEBSITE_INSTANCE_ID"))
    || appServiceOrigin.PathAndQuery != "/" || appServiceOrigin.Fragment.Length > 0))
    throw new InvalidOperationException("AppServiceOrigin requires an App Service worker and a bare HTTPS origin.");
var activationUrl = OptionalHttpsUrl(config["Guidance:ActivationUrl"], "ActivationUrl")?.AbsoluteUri;
if (paired && (contextId != null || activationUrl != null))
    throw new InvalidOperationException("The paired deployment uses resource policies. Clear the standalone context and activation URL.");
if (paired && live && (!pilotValid || peerOrigin == null || peerOrigin.PathAndQuery != "/" ||
    peerOrigin.Fragment.Length > 0 || peerOrigin.Host == appServiceOrigin?.Host))
    throw new InvalidOperationException("A paired pilot requires a user ID and a distinct HTTPS peer origin.");

builder.Services.AddDataProtection().AddKeyManagementOptions(options =>
    options.XmlRepository = new MemoryKeyRepository());
builder.Logging.AddFilter("Microsoft.AspNetCore.Hosting.Diagnostics", LogLevel.Warning);

if (live)
{
    if (!Guid.TryParse(config["AzureAd:TenantId"], out var directory) || directory == Guid.Empty
        || !Guid.TryParse(config["AzureAd:ClientId"], out var client) || client == Guid.Empty)
        throw new InvalidOperationException("Live mode requires the tenant and application GUIDs.");
    if (string.IsNullOrWhiteSpace(config["AzureAd:ClientSecret"])
        && !config.GetSection("AzureAd:ClientCredentials").GetChildren().Any())
        throw new InvalidOperationException("Provide a confidential client credential for live mode.");

    builder.Services.AddAuthentication(CookieAuthenticationDefaults.AuthenticationScheme)
        .AddMicrosoftIdentityWebApp(config.GetSection("AzureAd"))
        .EnableTokenAcquisitionToCallDownstreamApi(readMethods ? [Readiness.Scope] : [])
        .AddInMemoryTokenCaches();
    builder.Services.Configure<OpenIdConnectOptions>(OpenIdConnectDefaults.AuthenticationScheme, options =>
    {
        options.MapInboundClaims = false;
        options.SaveTokens = false;
        options.ResponseType = "code";
        options.UsePkce = true;
        options.TokenValidationParameters.ValidateIssuer = true;
        options.TokenValidationParameters.ValidateAudience = true;
        options.TokenValidationParameters.ValidAudience = client.ToString();
        if (role == "proof") options.Scope.Remove("offline_access");
        if (readMethods) options.Scope.Add(Readiness.Scope);
        var originalRedirect = options.Events.OnRedirectToIdentityProvider;
        options.Events.OnRedirectToIdentityProvider = async e =>
        {
            await originalRedirect(e);
            if (paired && e.Properties.Items.TryGetValue("pilotReference", out var reference))
                e.ProtocolMessage.SetParameter("client-request-id", reference);
            if (contextId is not null && e.Properties.Items.ContainsKey("check"))
                e.ProtocolMessage.SetParameter("claims", JsonSerializer.Serialize(new
                {
                    id_token = new { acrs = new { essential = true, value = contextId } }
                }));
        };
        var originalValidated = options.Events.OnTokenValidated;
        options.Events.OnTokenValidated = async e =>
        {
            await originalValidated(e);
            if (!Guid.TryParse(e.Principal?.GetTenantId(), out var tenant) || tenant != directory)
                e.Fail("Unexpected tenant.");
            else if (paired && !Readiness.IsPilot(e.Principal, directory, pilot))
                e.Fail("This account is outside the pilot.");
            else if (paired && e.Properties != null)
                e.Properties.Items["openedUtc"] = DateTimeOffset.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ");
        };
        options.Events.OnRemoteFailure = e =>
        {
            // Restrict the diagnostic to a protocol code or exception class.
            // Never send provider messages, claims or account identifiers to the page.
            var error = e.Failure?.GetBaseException();
            var code = Regex.Match(e.Failure?.ToString() ?? "", @"\b(?:AADSTS|IDW|IDX)\d{4,10}\b").Value;
            var message = error?.Message ?? "";
            string[] categories = ["Unexpected tenant","outside the pilot","Correlation failed",
                "unprotect","state is null","access_denied","invalid_client","invalid_request",
                "invalid_scope","authentication failed","invalid_grant","server_error"];
            var diagnostic = code.Length != 0 ? code : categories.FirstOrDefault(
              c => message.Contains(c, StringComparison.OrdinalIgnoreCase)) ?? error?.GetType().Name ?? "Incomplete";
            e.HandleResponse();
            e.Response.Redirect("/sign-in-incomplete?category=" + Uri.EscapeDataString(diagnostic));
            return Task.CompletedTask;
        };
    });
    builder.Services.Configure<CookieAuthenticationOptions>(CookieAuthenticationDefaults.AuthenticationScheme, options =>
    {
        options.Cookie.Name = "__Host-frank-" + role;
        options.Cookie.SecurePolicy = CookieSecurePolicy.Always;
        options.Cookie.HttpOnly = true;
        options.Cookie.SameSite = SameSiteMode.Lax;
        options.Cookie.Path = "/";
        options.ExpireTimeSpan = TimeSpan.FromMinutes(20);
        options.SlidingExpiration = false;
    });
    builder.Services.AddAntiforgery(o => o.Cookie.SecurePolicy = CookieSecurePolicy.Always);
    builder.Services.AddHttpClient("Graph", clientOptions => clientOptions.Timeout = TimeSpan.FromSeconds(15))
        .ConfigurePrimaryHttpMessageHandler(() => new HttpClientHandler { AllowAutoRedirect = false });
}

var app = builder.Build();
var site = Path.GetFullPath(config["Guidance:SiteRoot"] ?? Path.Combine(app.Environment.ContentRootPath, ".."));
var (profile, digest)=MethodProfile.Load(Path.Combine(site,"assets","method-profile.json"),Path.Combine(site,"assets","hardware-catalog.json"));
if (live && paired && !string.Equals(digest, config["Guidance:ProfileDigest"], StringComparison.OrdinalIgnoreCase))
    throw new InvalidOperationException("Method profile differs from the profile verified at provisioning.");
if (live && !paired && profile.KeysOnly) throw new InvalidOperationException("The key model restriction needs paired provisioning.");
// Preserve bookmarked diagram and gallery URLs from the earlier bilingual editions.
var legacyArtwork = new Dictionary<string, string>(StringComparer.Ordinal)
{
    ["/assets/visuals/de.html"] = "/assets/visuals/index.html"
};
foreach (var folder in new[] { "architecture", "blueprints", "method-cards", "visuals" })
{
    foreach (var file in Directory.EnumerateFiles(Path.Combine(site, "assets", folder), "*-en.*"))
    {
        var current = "/assets/" + folder + "/" + Path.GetFileName(file);
        legacyArtwork[current.Replace("-en.", "-de.", StringComparison.Ordinal)] = current;
    }
}
app.Use(async (http, next) =>
{
    // App Service front end enforces HTTPS. Use the operator's canonical origin for
    // OIDC redirects and secure cookies. Ignore caller-supplied forwarding headers.
    if (appServiceOrigin != null)
    {
        http.Request.Scheme = appServiceOrigin.Scheme;
        http.Request.Host = HostString.FromUriComponent(appServiceOrigin.Authority);
    }
    http.Response.Headers.CacheControl = "no-store";
    http.Response.Headers["X-Content-Type-Options"] = "nosniff";
    http.Response.Headers["Referrer-Policy"] = "no-referrer";
    http.Response.Headers["X-Frame-Options"] = "DENY";
    http.Response.Headers["Content-Security-Policy"] =
        "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'";
    if (paired) http.Response.Headers["X-Robots-Tag"] = "noindex, nofollow";
    if (http.Request.IsHttps) http.Response.Headers["Strict-Transport-Security"] = "max-age=31536000";
    if (live && !http.Request.IsHttps)
    {
        http.Response.StatusCode = StatusCodes.Status400BadRequest;
        await http.Response.WriteAsync("Open the configured HTTPS address for live mode.");
        return;
    }
    if ((HttpMethods.IsGet(http.Request.Method) || HttpMethods.IsHead(http.Request.Method))
        && legacyArtwork.TryGetValue(http.Request.Path.Value ?? "", out var artwork))
    {
        http.Response.Redirect(artwork + http.Request.QueryString, permanent: true);
        return;
    }
    await next();
});

app.UseStaticFiles(new StaticFileOptions
{
    FileProvider = new PhysicalFileProvider(Path.Combine(site, "assets")),
    RequestPath = "/assets"
});

app.MapGet("/", () => role == "proof" ? Results.Redirect("/checker.html") : Results.File(Path.Combine(site, "index.html"), "text/html;charset=utf-8"));
foreach (var page in new[] { "index.html", "guides.html", "checker.html", "azure.html", "front-door.html", "migration.html", "compare.html" })
{
    if (role == "proof" && page != "checker.html" && peer != null) {
        app.MapGet("/" + page, () => Results.Redirect(peer + "/" + page));
        continue;
    }
    app.MapGet("/" + page, () => Results.File(Path.Combine(site, page), "text/html;charset=utf-8"));
}
foreach (var document in new[] { "README.md", "BUILD.md", "ARTWORK.md", "LICENSE", "azure/README.md", "azure/PILOT.md", "server/README.md" })
    app.MapGet("/" + document, () => Results.File(Path.Combine(site, document), "text/plain;charset=utf-8"));

app.MapGet("/api/config", () => Results.Ok(new { live, role, peer, profile, inventoryEnabled = live && readMethods, checkAvailable = live && contextId != null }));
if (live)
{
    app.UseAuthentication();
    app.MapGet("/login", (HttpContext http) =>
    {
        var properties = new AuthenticationProperties { RedirectUri = "/checker.html" };
        if (paired) properties.Items["pilotReference"] = Guid.NewGuid().ToString();
        if (http.Request.Query["check"] == "1")
        {
            if (contextId is null) return Info("Session check unavailable", "Your administrator can enable the phishing-resistant authentication context.");
            properties.Items["check"] = "1";
        }
        return Results.Challenge(properties, [OpenIdConnectDefaults.AuthenticationScheme]);
    });

    app.MapGet("/api/readiness", async (HttpContext http, IHttpClientFactory clients, ITokenAcquisition tokens) =>
    {
        if (http.User.Identity?.IsAuthenticated != true) return Results.Unauthorized();
        var inventory = readMethods
            ? await Readiness.ReadInventory(clients.CreateClient("Graph"), tokens, http.User, http.RequestAborted, profile)
            : Inventory.Unavailable;
        if (paired) {
            var props = (await http.AuthenticateAsync(CookieAuthenticationDefaults.AuthenticationScheme)).Properties;
            var reference = props?.GetString("pilotReference");
            var openedUtc = props?.GetString("openedUtc");
            return Results.Ok(new { role, openedUtc, reference, session = Readiness.PairSession(role),
                inventory = role == "proof" ? new Inventory("not-requested", []) : inventory });
        }
        return Results.Ok(new { session = Readiness.Session(http.User, contextId, activationUrl), inventory });
    });

    app.MapGet("/logout", (HttpContext http, IAntiforgery antiforgery) =>
    {
        if (http.User.Identity?.IsAuthenticated != true) return Results.Redirect("/checker.html");
        var token = antiforgery.GetAndStoreTokens(http);
        var form = $"""
            <form method="post" action="/logout">
              <input type="hidden" name="{HtmlEncoder.Default.Encode(token.FormFieldName)}" value="{HtmlEncoder.Default.Encode(token.RequestToken!)}">
              <button class="button" type="submit">Sign out</button>
            </form>
            """;
        return Info("Sign out", paired ? "This ends the local session on this host. Sign out on the other host separately. Your Microsoft session stays open." : "End this guidance session and return to the guide.", form);
    });

    app.MapPost("/logout", async (HttpContext http, IAntiforgery antiforgery) =>
    {
        if (http.User.Identity?.IsAuthenticated != true) return Results.Unauthorized();
        if (!await antiforgery.IsRequestValidAsync(http)) return Results.BadRequest();
        if (paired) {
            await http.SignOutAsync(CookieAuthenticationDefaults.AuthenticationScheme);
            return Results.Redirect("/checker.html");
        }
        return Results.SignOut(new AuthenticationProperties { RedirectUri = "/" },
            [CookieAuthenticationDefaults.AuthenticationScheme, OpenIdConnectDefaults.AuthenticationScheme]);
    });
}
else
{
    app.MapGet("/api/readiness", () => Results.Unauthorized());
    app.MapGet("/login", () => Info("Offline guide", "The site owner can enable Microsoft Entra sign-in when self-hosting this guide."));
    app.MapGet("/logout", () => Results.Redirect("/checker.html"));
}
app.MapGet("/sign-in-incomplete", () => Info("Sign-in incomplete", "Entra did not complete this request. Return to the checker to try again."));
app.Run();

static Uri? OptionalHttpsUrl(string? value, string name)
{
    if (string.IsNullOrWhiteSpace(value)) return null;
    if (!Uri.TryCreate(value, UriKind.Absolute, out var uri) || uri.Scheme != Uri.UriSchemeHttps
        || uri.UserInfo.Length != 0 || !uri.IsWellFormedOriginalString())
        throw new InvalidOperationException($"Configure {name} with a valid HTTPS URL.");
    return uri;
}

static IResult Info(string title, string body, string action = "") => Results.Content($$"""
    <!doctype html>
    <html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{{title}} · frank.cloud</title><link rel="stylesheet" href="/assets/site.css"></head>
    <body><main class="wrap"><p class="kicker">frank.cloud / Auth Guidance</p><h1>{{title}}</h1>
    <p>{{body}}</p>{{action}}<p><a href="/checker.html">Return to the checker</a></p></main></body></html>
    """, "text/html;charset=utf-8");

// The single-process adapter keeps cookie-protection keys alongside its in-memory token cache.
internal sealed class MemoryKeyRepository : Microsoft.AspNetCore.DataProtection.Repositories.IXmlRepository
{
    private readonly System.Collections.Concurrent.ConcurrentQueue<System.Xml.Linq.XElement> keys = new();
    public IReadOnlyCollection<System.Xml.Linq.XElement> GetAllElements() =>
        keys.Select(key => new System.Xml.Linq.XElement(key)).ToArray();
    public void StoreElement(System.Xml.Linq.XElement element, string friendlyName) =>
        keys.Enqueue(new System.Xml.Linq.XElement(element));
}
