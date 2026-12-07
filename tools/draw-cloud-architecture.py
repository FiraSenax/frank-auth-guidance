"""Build the bilingual frank.cloud architecture diagrams and their web index."""
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/blueprints"
ICONS = ROOT / "tools/architecture-icons"
SOURCES = json.loads((ICONS / "sources.json").read_text())
SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", XLINK)

INK, MUTED = "#122c42", "#3f596b"
BLUE, PURPLE, TEAL = "#006c9c", "#655098", "#007267"
EN = "https://learn.microsoft.com/en-us/entra/architecture/architecture-icons"
AZ = "https://learn.microsoft.com/en-us/azure/architecture/icons/"
PACK = "https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.3.0/authguidance-architecture.zip"
VIEWS = ("rebuild", "access", "f1", "medium", "best", "compare")


def rect(x, y, w, h, fill, stroke="none", radius=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>'


def text(x, y, value, size=22, color=INK, weight=400, *, end=False, max_x=None):
    anchor = ' text-anchor="end"' if end else ""
    boundary = f' data-right="{max_x}"' if max_x is not None else ""
    return f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}"{anchor}{boundary}>{escape(value)}</text>'


def route(points, color=BLUE, arrow=True, dashed=False):
    key = {BLUE: "route", PURPLE: "trust", TEAL: "data"}[color]
    tail = f' marker-end="url(#{key})"' if arrow else ""
    dash = ' stroke-dasharray="8 6"' if dashed else ""
    return f'<path d="{points}" fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"{dash}{tail}/>'


def dot(x, y, color=BLUE):
    return f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"/>'


def symbol(key):
    """Namespace paint references while retaining Microsoft's paths, viewBox and colors."""
    raw = (ICONS / (key + ".svg")).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCES["icons"][key]["sha256"]:
        raise ValueError(f"Microsoft source differs from the recorded download: {key}")
    icon = ET.fromstring(raw)
    art = ET.Element(f"{{{SVG}}}symbol", {"id": "ms-" + key, "viewBox": icon.attrib["viewBox"],
                                           "preserveAspectRatio": "xMidYMid meet"})
    ids = {e.attrib["id"]: key + "-" + e.attrib["id"] for e in icon.iter() if "id" in e.attrib}
    for child in list(icon):
        for e in child.iter():
            if "id" in e.attrib:
                e.set("id", ids[e.attrib["id"]])
            for attr, value in list(e.attrib.items()):
                value = re.sub(r"url\(#([^)]+)\)", lambda m: "url(#" + ids[m[1]] + ")", value)
                if attr in ("href", f"{{{XLINK}}}href") and value.startswith("#"):
                    value = "#" + ids[value[1:]]
                e.set(attr, value)
        art.append(child)
    return ET.tostring(art, encoding="unicode")


def icon(key, x, y, size):
    return f'<use href="#ms-{key}" xlink:href="#ms-{key}" x="{x}" y="{y}" width="{size}" height="{size}" aria-hidden="true"/>'


def zone(x, y, w, h, name, key=None):
    start = x + (62 if key else 22)
    result = rect(x, y, w, h, "#eaf1f6", "#a9bfce", 18)
    if key:
        result += icon(key, x + 20, y + 13, 30)
    return result + text(start, y + 36, name, 20, INK, 700, max_x=x + w - 12)


def node(x, y, w, key, title, detail, note="", *, h=108):
    result = rect(x, y, w, h, "#ffffff", "#a7bdcb", 14)
    start = x + (86 if key else 19)
    if key:
        result += icon(key, x + 17, y + (h - 54) / 2, 54)
    height = 22 if note else 28
    top = y + (h - height * (2 if note else 1)) / 2 + 7
    result += text(start, top, title, 20 if key == "frontdoor" else 22, INK, 700, max_x=x + w - 11)
    result += text(start, top + height, detail, 18, MUTED, max_x=x + w - 10)
    if note:
        result += text(start, top + height * 2, note, 18, MUTED, max_x=x + w - 10)
    return result


def notes(title, left, right, right_title, key=None):
    x = 138 if key else 78
    s = rect(54, 779, 1492, 143, "#122d43", radius=16)
    if key:
        s += rect(76, 811, 48, 48, "#eff7fa", radius=9) + icon(key, 81, 816, 38)
    s += text(x, 821, title, 18, "#88e0eb", 700)
    for i, line in enumerate(left):
        s += text(x, 860 + 29*i, line, 22, "#f1f6fa", max_x=783)
    s += '<path d="M804 801V899" stroke="#516676"/>'
    s += text(835, 821, right_title, 18, "#ace4d2", 700)
    for i, line in enumerate(right):
        s += text(835, 860 + 29*i, line, 22, "#f1f6fa", max_x=1515)
    return s


def view_descriptions(de):
    def L(a,b): return b if de else a
    return {
        "rebuild": L("The sanitized build kit deploys one application package in two roles. Front Door Standard sends uncached HTTPS to two restricted public origins on a shared P1v3 plan. Autoscale allows one to three workers. Each managed identity has its own Blob container for its data-protection key ring and its own wrapping key in Key Vault. VNet integration and private endpoints connect both apps to those services. The rebuild selects managed edge certificates. The source runbook describes manually enrolled certificates in the original environment. The kit reconstructs the deployment from release files and a saved configuration snapshot. Its current production settings were not independently verified.",
                     "Das bereinigte Build-Paket nutzt dieselbe Anwendung in zwei Rollen. Front Door Standard leitet HTTPS ohne Caching an zwei gefilterte öffentliche App-Ursprünge auf einem gemeinsamen P1v3-Plan. Autoscale sieht einen bis drei Worker vor. Jede Managed Identity erhält einen eigenen Blob-Container für den Data-Protection-Schlüsselbund und einen eigenen Wrapping-Key in Key Vault. VNet-Integration und private Endpunkte verbinden beide Apps mit diesen Diensten. Der Rebuild nutzt verwaltete Edge-Zertifikate. Für das Original nennt das Runbook manuell beantragte Zertifikate. Grundlage sind Release-Dateien und ein gespeicherter Konfigurationsstand. Der aktuelle Produktionszustand ließ sich damit nicht unabhängig bestätigen."),
        "access": L("App A applies an MFA baseline and reads only the signed-in member’s authentication methods with delegated UserAuthenticationMethod.Read. App B is a separate relying party with a phishing-resistant MFA policy. Entra can reuse an eligible earlier authentication. An operator can examine the matching sign-in event to establish the method used. The policy plan in the pilot is report-only.",
                    "App A verlangt MFA und liest mit dem delegierten Recht UserAuthenticationMethod.Read die Methoden des angemeldeten Kontos. Für App B gilt eine eigene Richtlinie mit phishingresistenter MFA. Entra kann eine frühere geeignete Anmeldung anrechnen. Welche Methode zum Einsatz kam, lässt sich im passenden Anmeldeereignis prüfen. Der Richtlinienplan im Piloten läuft im Berichtsmodus."),
        "f1": L("Both public Azure hostnames reach separate App Service sites on the same Free F1 plan in West Europe. Each site has its own user-assigned managed identity and its own federated app registration. Free hosting has a daily CPU quota, cold starts and no uptime SLA. Conditional Access needs the appropriate Entra licensing.",
                "Zwei öffentliche Azure-Hostnamen führen zu zwei App-Service-Websites auf demselben Free-F1-Plan in West Europe. Jede Website hat eine eigene benutzerzugewiesene Managed Identity und eine eigene föderierte App-Registrierung. F1 hat ein tägliches CPU-Kontingent, Kaltstarts und kein Verfügbarkeits-SLA. Conditional Access setzt passende Entra-Lizenzen voraus."),
        "medium": L("The proposed Front Door Standard design sends each hostname to its own public origin. App Service restricts ingress to the Front Door service tag and the intended profile ID together. Custom WAF rules protect the public entry, and the publishing endpoint has a separate restriction. One B1 worker is a shared point of failure.",
                    "Im Entwurf leitet Front Door Standard jeden Hostnamen an einen eigenen öffentlichen Ursprung. App Service prüft den Service-Tag und die ID des Front-Door-Profils gemeinsam. Eigene WAF-Regeln schützen den Einstieg, für den Deployment-Endpunkt gilt eine separate Einschränkung. Der einzelne B1-Worker bleibt ein gemeinsamer Ausfallpunkt."),
        "best": L("Front Door Premium and managed WAF rules protect the public entry. Two approved Private Link connections lead to the apps with public network access disabled. The design specifies at least two zone-redundant P1v3 workers, private deployment access, persistent key rings per app and a distributed token cache for app A. A regional outage still needs a recovery plan.",
                  "Front Door Premium und verwaltete WAF-Regeln schützen den öffentlichen Einstieg. Zwei genehmigte Private-Link-Verbindungen führen zu den Apps mit deaktiviertem öffentlichem Zugriff. Vorgesehen sind mindestens zwei zonenredundante P1v3-Worker, ein privater Deployment-Weg, persistente Schlüsselbunde je App und ein verteilter Token-Cache für App A. Für den Ausfall der Region braucht es weiterhin einen Wiederanlaufplan."),
        "compare": L("Compare F1 for a scoped pilot, the one-worker Medium design with a filtered public origin, and the Premium design with private origins and multiple workers. The original rebuild is a separate combination of Standard edge, P1v3 compute and private data services.",
                     "Vergleiche F1 für einen begrenzten Piloten, Medium mit einem Worker und gefilterten öffentlichen Ursprüngen und den Premium-Entwurf mit privaten Ursprüngen und mehreren Workern. Der Original-Rebuild kombiniert separat eine Standard-Edge, P1v3-Rechenleistung und private Datendienste.")}


def diagram_info(view, de):
    def L(a,b): return b if de else a
    return {
        "rebuild": (L("Inside the original rebuild","Die Architektur des Original-Rebuilds"),
                    L("Front Door routes two employee apps. Private endpoints protect their session keys.","Front Door verteilt Anfragen auf zwei Apps. Private Endpunkte schützen ihre Sitzungsschlüssel."),
                    L("Reconstructed from the build kit","Aus dem Build-Paket rekonstruiert")),
        "access": (L("Two apps, two access decisions","Zwei Apps, zwei Zugriffsentscheidungen"),
                   L("Follow the same employee through two Entra registrations and two Conditional Access policies.","Dieselbe Person meldet sich an zwei Entra-Registrierungen mit getrennten Conditional-Access-Richtlinien an."),
                   L("Live policy model · frank.cloud","Aktives Richtlinienmodell · frank.cloud")),
        "f1": (L("The live Azure F1 pilot","Der laufende Azure-F1-Pilot"),
               L("Two public App Service sites share compute. Each site has its own identity and registration.","Zwei öffentliche App-Service-Websites teilen sich die Rechenleistung. Jede hat eine eigene Identität und Registrierung."),
               L("Deployed · West Europe","Bereitgestellt · West Europe")),
        "medium": (L("Medium Security","Medium Security"),
                   L("Front Door Standard filters HTTP traffic before it reaches two restricted public origins.","Front Door Standard filtert Anfragen vor den zwei zugriffsbeschränkten öffentlichen App-Ursprüngen."),
                   L("Reference design","Referenzentwurf")),
        "best": (L("Best Security","Best Security"),
                 L("Front Door Premium reaches each application through an approved Private Link connection.","Front Door Premium erreicht jede Anwendung über eine eigene genehmigte Private-Link-Verbindung."),
                 L("Reference design","Referenzentwurf")),
        "compare": (L("Where does each request enter?","Wo kommt die Anfrage an?"),
                    L("Compare the public entry point, origin exposure and compute in the three frank.cloud options.","Vergleiche den öffentlichen Einstieg, die Erreichbarkeit der Apps und die Worker der drei Varianten."),
                    L("One live pilot · two designs","Ein Live-Pilot · zwei Entwürfe")),
    }[view]


def rebuild(L):
    s = zone(287, 274, 313, 452, L("Public edge","Öffentlicher Einstieg"))
    s += zone(662, 274, 377, 452, "Azure App Service")
    s += zone(1112, 274, 434, 452, L("Private data services","Private Datendienste"), "vnet")
    s += route("M244 495H305")
    s += route("M575 495H630V390H683") + route("M630 495V557H683") + dot(630, 495)
    s += route("M437 429V403", arrow=False, dashed=True)
    s += route("M1017 390H1076V557H1017", TEAL, arrow=False)
    s += route("M1076 390H1132", TEAL) + route("M1076 557H1132", TEAL)
    s += dot(1076,390,TEAL) + dot(1076,557,TEAL)
    s += node(54, 441, 190, "browser", "Browser", "HTTPS")
    s += node(307, 329, 269, "waf", "Azure WAF", L("Custom rules","Eigene Regeln"), h=74)
    s += node(307, 436, 269, "frontdoor", "Azure Front Door", "Standard", h=118)
    s += text(311, 612, L("Origin access filter","Filter am App-Ursprung"), 19, INK, 700)
    s += text(311, 643, "AzureFrontDoor.Backend", 18, MUTED)
    s += text(311, 672, "+ X-Azure-FDID", 18, MUTED)
    s += node(684, 336, 333, "app", "App A · Advisor", L("Assigned members","Zugewiesene Mitglieder"), L("Own method inventory","Eigene Anmeldemethoden"))
    s += node(684, 503, 333, "app", "App B · Checker", L("Separate registration","Eigene Registrierung"), L("Access under policy","Zugriff gemäß Richtlinie"))
    s += icon("plan", 687, 644, 39) + text(741, 667, "Linux App Service Plan · P1v3", 19, INK, 700)
    s += text(741, 693, L("Autoscale 1–3 workers","Autoscale 1–3 Worker"), 18, MUTED)
    s += node(1133, 336, 391, "storage", "Azure Blob Storage", L("Key ring per app","Schlüsselbund je App"), L("Private endpoint","Privater Endpunkt"))
    s += node(1133, 503, 391, "vault", "Azure Key Vault", L("Wrapping key per app","Wrapping-Key je App"), L("Private endpoint","Privater Endpunkt"))
    s += text(1135, 654, L("Both apps use both services.","Beide Apps nutzen beide Dienste."), 19, INK, 700)
    s += text(1135, 684, L("Role-scoped access over the VNet.","Rollengebundener Zugriff über das VNet."), 18, MUTED)
    return s + notes("Azure Monitor · Log Analytics",
        [L("Front Door, App Service and Key Vault send diagnostics.","Front Door, App Service und Key Vault liefern Diagnosedaten."),
         L("HTTP log ingestion removes cookies and query strings.","Die HTTP-Logtransformation entfernt Cookies und Querystrings.")],
        [L("The app origins have filtered public endpoints.","Die App-Ursprünge sind öffentlich und gefiltert."),
         L("The rebuild uses managed Front Door certificates.","Der Rebuild nutzt verwaltete Front-Door-Zertifikate.")],
        L("Reading the ingress path","Der Weg zur Anwendung"), "logs")


def access(L):
    s = zone(320, 271, 763, 456, "Microsoft Entra ID", "entra")
    s += zone(1140, 271, 407, 456, L("Result in the application","Ergebnis in der Anwendung"))
    s += route("M258 505H289V400H344") + route("M289 505V594H344") + dot(289,505)
    for y in (400,594):
        s += route(f"M661 {y}H732") + route(f"M1057 {y}H1162")
    s += node(54,451,204,"browser","Browser",L("Employee","Mitarbeiter"))
    s += node(345,346,316,"registration","App A · Advisor",L("App registration","App-Registrierung"))
    s += node(345,540,316,"registration","App B · Checker",L("App registration","App-Registrierung"))
    s += node(734,346,323,"policy","Conditional Access","MFA")
    s += node(734,540,323,"policy","Conditional Access",L("Phishing-resistant MFA","Phishingresistente MFA"))
    s += node(1164,346,360,"app",L("App A reads Graph","App A liest Graph"),L("Delegated access","Delegierter Zugriff"),L("Own registrations","Eigene Registrierungen"))
    s += node(1164,540,360,"app",L("App B opens","App B öffnet sich"),L("Policy satisfied","Richtlinie erfüllt"),L("Method inventory stays in A","Methodeninventar in App A"))
    return s + notes("Microsoft Graph · UserAuthenticationMethod.Read",
        [L("Only A reads the signed-in user’s authentication methods.","Nur A liest die Anmeldemethoden des angemeldeten Kontos."),
         L("A registration is evidence of enrollment.","Die Registrierung belegt die Einrichtung.")],
        [L("B proves access under its policy. For a fresh method test,","B belegt den Zugriff unter seiner Richtlinie. Für den Methodentest"),
         L("inspect Authentication Details for that sign-in.","die Authentifizierungsdetails dieser Anmeldung prüfen.")],
        L("Sign-in evidence","Anmeldenachweis"))


def pilot(L):
    s = zone(316, 273, 723, 455, "Azure App Service Plan · Free F1", "plan")
    s += zone(1139, 273, 405, 455, "Microsoft Entra ID", "entra")
    s += route("M254 503H281V399H336") + route("M281 503V590H336") + dot(281,503)
    for y in (399,590):
        s += route(f"M628 {y}H706", PURPLE, dashed=True)
        s += route(f"M1017 {y}H1161", PURPLE, dashed=True)
    s += node(54,449,200,"browser","Browser","HTTPS")
    for role, y, title in (("A",345,"Advisor"),("B",536,"Checker")):
        s += node(338,y,290,"app","App "+role+" · "+title,L("Public Azure hostname","Öffentlicher Azure-Host"))
        s += node(708,y,309,"identity","Managed Identity "+role,L("User-assigned","Benutzerzugewiesen"))
        s += node(1163,y,359,"registration",L("App registration ","App-Registrierung ")+role,
                  L("Federated credential","Föderierte Anmeldedaten"))
    return s + notes(L("What one F1 plan provides","Was der F1-Plan leistet"),
        [L("Two sites share the free compute tier in West Europe.","Beide Websites teilen sich Free F1 in West Europe."),
         L("Azure addresses accept direct HTTPS requests.","Azure-Adressen nehmen HTTPS direkt entgegen.")],
        [L("Cold starts, daily CPU quota and no uptime SLA.","Kaltstarts, tägliches CPU-Kontingent und kein SLA."),
         L("Entra licensing and sign-in policy are separate decisions.","Entra-Lizenzen und Anmelderichtlinien separat einplanen.")],
        L("Operating limits","Betriebsgrenzen"))


def edge(L, premium):
    tier = "Premium" if premium else "Standard"
    guard = "Azure Private Link" if premium else L("Origin access filter","Filter am Ursprung")
    s = zone(292,274,310,452,L("Public edge","Öffentlicher Einstieg"))
    s += zone(665,274,362,452,L("Path to the origins","Weg zu den App-Ursprüngen"))
    s += zone(1096,274,449,452,"Azure App Service", "app")
    s += route("M246 498H310") + route("M583 498H684") + route("M1007 498H1055V397H1116") + route("M1055 498V579H1116") + dot(1055,498)
    s += route("M438 443V401", arrow=False, dashed=True)
    s += node(54,444,192,"browser","Browser","HTTPS")
    s += node(312,328,270,"waf","Azure WAF",L("Managed rules","Verwaltete Regeln") if premium else L("Custom rules","Eigene Regeln"),h=73)
    s += node(312,444,271,"frontdoor","Azure Front Door",tier)
    s += node(686,444,321,"private" if premium else None,guard,
              L("One link per origin","Eine Verbindung je App") if premium else "AzureFrontDoor.Backend",
              L("Approval required","Freigabe erforderlich") if premium else "+ X-Azure-FDID")
    s += text(686,630,L("Publishing endpoint","Deployment-Endpunkt"),19,INK,700)
    s += text(686,663,L("Private SCM connectivity","Privater SCM-Zugang") if premium else L("Separate SCM restriction","Separate SCM-Zugriffsregel"),18,MUTED)
    for role,y,title in (("A",343,"Advisor"),("B",525,"Checker")):
        s += node(1118,y,406,"app","App "+role+" · "+title,
                  L("Public access disabled","Öffentlicher Zugriff deaktiviert") if premium else L("Restricted public origin","Gefilterter öffentlicher Ursprung"))
    s += icon("plan",1122,657,36) + text(1174,681,"P1v3 · "+L("2+ zone-redundant workers","ab 2 zonenredundanten Workern") if premium else "B1 · "+L("1 dedicated worker","1 dedizierter Worker"),18,INK,700)
    if premium:
        return s + notes(L("Application prerequisite","Voraussetzung der Anwendung"),
            [L("Persist each app’s key ring and distribute A’s token cache.","Schlüsselbund je App speichern. Token-Cache von A verteilen."),
             L("Workers must read the state for their own role.","Worker müssen auf den Zustand ihrer Rolle zugreifen können.")],
            [L("Zone redundancy still leaves a regional outage scenario.","Trotz Zonenredundanz kann die gesamte Region ausfallen."),
             L("Budget for Premium, workers, private operations and logs.","Premium, Worker, privaten Betrieb und Logs einplanen.")],
            L("Remaining limit","Verbleibende Grenze"))
    return s + notes(L("What the operator maintains","Betrieb der Filter"),
        [L("Allow the Front Door service tag and the exact profile ID.","Front-Door-Service-Tag und exakte Profil-ID kombinieren."),
         L("Apply custom WAF rules and disable caching for sign-in.","Eigene WAF-Regeln pflegen. Die Anmeldung vom Cache ausnehmen.")],
        [L("Both applications depend on one worker and one region.","Beide Apps hängen an einem Worker und einer Region."),
         L("The app origins retain public endpoints.","Die App-Ursprünge behalten öffentliche Endpunkte.")],
        L("Remaining limit","Verbleibende Grenze"))


def compare(L):
    s = zone(54,273,1492,474,L("Request path and hosting","Anfragepfad und Hosting"))
    columns=[(76,L("Option","Variante")),(351,L("Public entry","Öffentlicher Einstieg")),(793,L("Origin reachability","App-Ursprung")),(1242,L("App workers","App-Worker"))]
    for x,label in columns:
        s+=text(x,352,label,19,MUTED,700)
    for i,(name,stage,entry,protection,capacity,edge_icon) in enumerate([
        ("Free F1",L("Live pilot","Live-Pilot"),L("Direct HTTPS","Direktes HTTPS"),L("Public Azure hostname","Öffentliche Azure-Adresse"),"Free F1","browser"),
        ("Medium Security",L("Design","Entwurf"),"Front Door Standard",L("Service tag + profile ID","Service-Tag + Profil-ID"),L("B1 · 1 worker","B1 · 1 Worker"),"frontdoor"),
        ("Best Security",L("Design","Entwurf"),"Front Door Premium",L("Two private origins","Zwei private Ursprünge"),L("P1v3 · 2+ workers","P1v3 · ≥2 Worker"),"frontdoor")]):
        y=377+i*116
        s+=rect(71,y,1457,97,"#ffffff","#b8cad5",12)
        s+=text(92,y+42,name,24,INK,700)+text(92,y+70,stage,18,MUTED)
        s+=icon(edge_icon,354,y+25,46)+text(417,y+57,entry,22,INK,700,max_x=725)
        s+=route(f"M715 {y+49}H765",arrow=True)+text(794,y+57,protection,21,INK,700,max_x=1128)
        s+=route(f"M1145 {y+49}H1201",arrow=True)+icon("plan",1240,y+26,45)+text(1302,y+57,capacity,20,INK,700,max_x=1518)
    return s + notes(L("Same identity requirements for these three options","Dieselben Identitätsanforderungen in den drei Varianten"),
        [L("A reads the member’s methods. B requires phishing-resistant MFA.","A liest eigene Methoden. B verlangt phishingresistente MFA."),
         L("A stronger edge does not change those policy assignments.","Die Richtlinienzuweisung bleibt unabhängig von der Edge-Wahl.")],
        [L("The source rebuild uses Standard with P1v3 and private key stores.","Der Rebuild nutzt Standard mit P1v3 und privaten Schlüsseldiensten."),
         L("Its dedicated diagram shows where Private Link terminates.","Sein eigenes Diagramm zeigt, wo die privaten Verbindungen enden.")],
        L("Original rebuild","Original-Rebuild"))


def render(view, lang):
    de = lang=="de"
    def L(a,b): return b if de else a
    title, sub, status = diagram_info(view, de)
    drawing = {"rebuild":rebuild,"access":access,"f1":pilot,"medium":lambda l:edge(l,False),
               "best":lambda l:edge(l,True),"compare":compare}[view](L)
    used=sorted(set(re.findall(r'href="#ms-([\w-]+)"', drawing)))
    defs=''.join(symbol(key) for key in used)
    for k,color in (("route",BLUE),("trust",PURPLE),("data",TEAL)):
        defs+=f'<marker id="{k}" viewBox="0 0 10 10" refX="8" refY="5" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" orient="auto-start-reverse"><path d="m1 1 7 4-7 4" fill="none" stroke="{color}" stroke-width="2"/></marker>'
    defs+='<linearGradient id="header" x2="1" y2="0" gradientUnits="objectBoundingBox"><stop stop-color="#0e1831"/><stop offset="1" stop-color="#173d52"/></linearGradient><pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#cad7df"/></pattern>'
    header=rect(0,0,1600,1000,"#f4f8fa")+rect(0,184,1600,568,"url(#grid)")+rect(0,0,1600,183,"url(#header)")
    header+=text(55,47,"frank.cloud",28,"#ffffff",700)+text(223,46,"AUTHGUIDANCE",17,"#9fcbda",700)
    header+=text(1541,47,status,20,"#9de9ed",700,end=True)
    header+=text(54,118,title,51,"#ffffff",700,max_x=1540)
    header+=text(56,158,sub,23,"#d4e4ee",max_x=1540)
    band={
      "rebuild": (L("Ingress","Anfragepfad"),L("Both apps reach private data services","Beide Apps nutzen private Datendienste")),
      "f1": ("HTTPS",L("Managed identity federation","Föderierte Identität")),
      "access": (L("Logical sign-in flow","Logischer Ablauf der Anmeldung"),""),
      "medium": ("HTTPS",L("App A and B have separate hostnames","App A und B haben getrennte Hostnamen")),
      "best": ("HTTPS",L("Two private origin connections","Zwei private Verbindungen zu den Apps")),
      "compare": (L("Read each row from left to right","Jede Zeile von links nach rechts lesen"),"")}[view]
    header+=route("M57 231H107")+text(122,238,band[0],20,INK,700)
    if band[1]:
        if view in ("f1","rebuild"):
            header+=route("M789 231H842",PURPLE if view=="f1" else TEAL,dashed=view=="f1")
            header+=text(859,238,band[1],20,MUTED)
        else:
            header+=text(1540,238,band[1],20,MUTED,end=True)
    footer=text(56,966,L("Microsoft product icons © Microsoft. Diagram by frank.cloud.","Microsoft-Produktsymbole © Microsoft. Diagramm von frank.cloud."),17,MUTED)
    footer+=text(1541,966,"frank.cloud  /  Authguidance",18,INK,700,end=True)
    desc = status + ". " + view_descriptions(de)[view]
    return f'<svg xmlns="{SVG}" xmlns:xlink="{XLINK}" lang="{lang}" viewBox="0 0 1600 1000" width="1600" height="1000" role="img" aria-labelledby="title description"><title id="title">{escape(title)}</title><desc id="description">{escape(desc)}</desc><metadata>{escape(AZ+" "+EN)}</metadata><defs>{defs}</defs>{header}{drawing}{footer}</svg>\n'


def gallery(lang):
    de = lang=="de"
    def L(a,b): return b if de else a
    other = "en" if de else "de"
    home = "de.html" if de else "index.html"
    descriptions = view_descriptions(de)
    labels={"rebuild":L("Original rebuild","Original-Rebuild"),"access":L("Sign-in","Anmeldung"),"f1":"F1",
            "medium":"Medium","best":"Best","compare":L("Comparison","Vergleich")}
    title=L("Entra and Azure architecture","Entra- und Azure-Architektur")
    nav="".join(f'<a href="#{key}">{label}</a>' for key,label in labels.items())
    cards=[]
    for view in VIEWS:
        name,sub,status=diagram_info(view,de)
        image=f'../blueprints/{view}-{lang}'
        explanation=descriptions[view]
        cards.append(f'''<section id="{view}" class="atlas-section"><p class="kicker">{escape(status)}</p>
<h2>{escape(name)}</h2><p class="atlas-summary">{escape(sub)}</p>
<figure><a href="{image}.webp" aria-label="{escape(L("Open full-size diagram","Diagramm in voller Größe öffnen")+" · "+name)}"><img src="{image}.webp" width="1600" height="1000" alt="{escape(sub)}" loading="{'eager' if view=='rebuild' else 'lazy'}"></a>
<figcaption><a href="{image}.svg" download>{L('Editable SVG','Bearbeitbares SVG')} ↓</a> <a href="{image}.webp" download>WebP ↓</a></figcaption></figure>
<details><summary>{L("Read the diagram as text","Diagramm als Text lesen")}</summary><p>{escape(explanation)}</p></details></section>''')
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>{title} · frank.cloud</title><link rel="icon" href="../mark.svg"><link rel="stylesheet" href="gallery.css"></head><body>
<a class="skip" href="#main">{L("Skip to content","Zum Inhalt")}</a><header><div class="wrap mast"><div class="tagline"><a class="brand" href="../../index.html">frank<i>.</i>cloud</a><span>Authguidance</span></div><nav class="links"><a href="{home}">{L("Gallery","Galerie")}</a><a href="architecture-{other}.html" lang="{other}">{L("Deutsch","English")}</a></nav></div></header>
<main id="main" class="wrap atlas"><h1>{title}</h1>
<p class="lead">{L("Trace a sign-in, its hosting path and the keys that protect the session.","Verfolge die Anmeldung, den Weg durch Azure und die Schlüssel, die die Sitzung absichern.")}</p>
<nav class="local" aria-label="{L("Architecture views","Architekturansichten")}">{nav}</nav>
<div class="actions"><a href="{PACK}">{L("All diagrams in English and German","Alle Diagramme auf Deutsch und Englisch")} · SVG / PNG / WebP ↓</a></div>
{''.join(cards)}</main>
<footer><div class="wrap foot"><span>{L("Microsoft product icons © Microsoft. Diagrams by frank.cloud.","Microsoft-Produktsymbole © Microsoft. Diagramme von frank.cloud.")}</span><div class="links"><a href="{AZ}">Azure Architecture Center</a><a href="{EN}">Microsoft Entra</a></div></div></footer></body></html>
'''


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    for lang in ("de","en"):
        for view in VIEWS:
            (OUT/f"{view}-{lang}.svg").write_text(render(view,lang))
        (ROOT/f"assets/visuals/architecture-{lang}.html").write_text(gallery(lang))
