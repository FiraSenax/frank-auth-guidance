"""Rebuild the bilingual Azure hosting comparison, individual plates and accessible guide."""
from pathlib import Path
from html import escape as E
from runpy import run_path

root=Path(__file__).resolve().parents[1]
g=run_path(str(root/'tools/draw-architecture.py'))
t,tag,box,path,arrow,glyph,prism,document=[g[k] for k in ('t','tag','box','path','arrow','glyph','prism','document')]
ink,muted,white,blue,teal,violet=[g[k] for k in ('ink','muted','white','blue','teal','violet')]
out=root/'assets/architecture'
sources=[
('Free F1 & Basic B1','https://azure.microsoft.com/en-us/pricing/details/app-service/linux/?azure-portal=true'),
('Front Door Standard / Premium','https://learn.microsoft.com/en-us/azure/frontdoor/front-door-cdn-comparison'),
('Front Door → App Service','https://learn.microsoft.com/en-us/azure/frontdoor/origin-security'),
('Front Door Private Link','https://learn.microsoft.com/en-us/azure/frontdoor/standard-premium/how-to-enable-private-link-web-app'),
('App Service · Availability Zones','https://learn.microsoft.com/en-us/azure/reliability/reliability-app-service'),
('Front Door · Pricing','https://azure.microsoft.com/en-us/pricing/details/frontdoor/'),
('Entra · Conditional Access','https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview#license-requirements')]

def rows(de):
    L=lambda en,ge:ge if de else en
    return [
       dict(id='f1', name='Pilot · Free F1',status=L('DEPLOYED','LIVE'),color=blue,short=L('Public Azure hostnames','Öffentliche Azure-Adressen'),
            subtitle=L('Two public Azure hostnames share a free Linux plan in West Europe.','Zwei öffentliche Azure-Adressen teilen sich einen kostenlosen Linux-Plan in West Europe.'),
            edge=L('Direct HTTPS','Direktes HTTPS'),edgeSub=L('Azure hostname','Azure-Adresse'),guard=L('Public origin','Öffentlicher Ursprung'),guardSub=L('No Front Door or WAF','Ohne Front Door und WAF'),host='Linux Free F1',hostSub=L('Shared compute','Geteilte Rechenleistung'),
            gain=L('Protected account views','Geschützte Kontoansichten'),gainText=L('App A requires MFA to show the signed-in user’s registrations. App B requires phishing-resistant MFA. Anonymous visitors can open the static guide.','App A verlangt MFA für die eigenen registrierten Methoden. App B verlangt phishingresistente MFA. Der statische Guide ist öffentlich lesbar.'),
            limit=L('No uptime guarantee','Keine Verfügbarkeitszusage'),limitText=L('Free F1 has no SLA or Always On. The CPU allowance is 60 minutes per app per day. A cold start can delay sign-in and an exhausted quota can interrupt the pilot. Microsoft does not support production workloads on this tier.','F1 hat kein SLA und kein Always On. Pro App stehen täglich 60 CPU-Minuten zur Verfügung. Ein Kaltstart kann die Anmeldung verzögern. Ist das Kontingent verbraucht, kann der Pilot ausfallen. Microsoft unterstützt F1 für Produktionslasten nicht.'),
            cost=L('Free hosting','Kostenloses Hosting'),costText=L('The F1 plan carries no compute charge. Conditional Access still requires suitable Entra user licences such as P1. There is no separate edge bill.','Für den F1-Plan fallen keine Compute-Gebühren an. Conditional Access braucht weiterhin passende Entra-Benutzerlizenzen wie P1. Kosten für Front Door entfallen.'),
            ops=L('One region. A process restart ends the local session.','Eine Region. Ein Prozessneustart beendet die lokale Sitzung.'),
            riskLines=[L('No SLA or Always On','Kein SLA, kein Always On'),L('60 CPU minutes per app per day','60 CPU-Minuten je App und Tag')],costLines=[L('Free App Service hosting','App Service kostenlos'),L('Entra licensing is separate','Entra-Lizenzen separat')]),
       dict(id='medium',name='Medium Security',status=L('PROPOSED','ENTWURF'),color=teal,short=L('Restricted public origin','Öffentlicher Ursprung mit Filter'),
            subtitle=L('One Front Door Standard profile routes two hostnames to their corresponding apps.','Ein Front-Door-Standard-Profil leitet zwei Hostnamen an die jeweils zugehörige App.'),
            edge='Front Door Standard',edgeSub=L('Custom WAF rules','Eigene WAF-Regeln'),guard=L('Origin filter','Ursprungsfilter'),guardSub=L('Service tag + profile ID','Service-Tag + Profil-ID'),host='App Service B1',hostSub=L('One dedicated worker','Ein dedizierter Worker'),
            gain=L('One permitted entry path','Ein erlaubter Zugangsweg'),gainText=L('Attach custom WAF and rate-limit rules to both routes. On each public origin allow AzureFrontDoor.Backend only together with the matching X-Azure-FDID. Deny every other request. Restrict the SCM publishing endpoint separately.','Verknüpfe beide Routen mit eigenen WAF-Regeln und Rate-Limits. Erlaube an beiden öffentlichen App-Endpunkten nur AzureFrontDoor.Backend zusammen mit der passenden X-Azure-FDID. Alle übrigen Anfragen werden abgewiesen. Beschränke den SCM-Publishingzugang separat.'),
            limit=L('Rules need an owner','Regeln brauchen Pflege'),limitText=L('The origins retain public endpoints. A configuration error can reopen them. Standard has no managed WAF rule sets and no Private Link to these origins. The single B1 worker in this design remains a point of failure for both apps.','Die App-Endpunkte bleiben öffentlich adressierbar. Eine Fehlkonfiguration kann sie wieder öffnen. Standard bietet weder verwaltete WAF-Regelsätze noch Private Link zum Ursprung. Der einzelne B1-Worker bleibt ein gemeinsamer Ausfallpunkt.'),
            cost=L('Edge plus dedicated compute','Edge und dedizierter Worker'),costText=L('Budget for one B1 plan, Front Door Standard, WAF usage, requests, data transfer and diagnostic logs. The design has one region and one worker.','Plane einen B1-Plan, Front Door Standard, WAF-Nutzung, Anfragen, Datentransfer und Diagnoseprotokolle ein. Der Entwurf nutzt eine Region und einen Worker.'),
            ops=L('Accept only edge traffic on both origins. Restrict SCM independently.','An beiden App-Ursprüngen nur die eigene Front Door zulassen. SCM separat absichern.'),
            riskLines=[L('Public origin needs both filters','Öffentlicher Ursprung braucht beide Filter'),L('One worker, no managed WAF rules','Ein Worker, keine verwalteten WAF-Regeln')],costLines=['B1 + Front Door Standard',L('WAF, traffic and logs','WAF, Datenverkehr und Logs')]),
       dict(id='best',name='Best Security',status=L('PROPOSED','ENTWURF'),color=violet,short=L('Private app origins','Private App-Ursprünge'),
            subtitle=L('Two private app origins and zone-redundant compute provide the strongest isolation of these three options.','Zwei private App-Ursprünge und zonenredundante Rechenleistung bieten hier die stärkste Abschirmung.'),
            edge='Front Door Premium',edgeSub=L('Managed WAF · prevention','Verwaltete WAF · Prävention'),guard='Private Link',guardSub=L('Public access disabled','Öffentlicher Zugriff aus'),host='App Service P1v3',hostSub=L('At least two instances','Mind. zwei Instanzen'),
            gain=L('Private path to both origins','Privater Pfad zu beiden Apps'),gainText=L('Approve Private Link separately for A and B, disable public network access on both sites, and associate a managed WAF policy with both routes. Tune in detection mode before enabling prevention. A private publishing runner needs its own network path and DNS for SCM.','Gib Private Link für A und B einzeln frei und schalte den öffentlichen Netzwerkzugriff an beiden Sites ab. Binde die verwaltete WAF an beide Routen, stimme die Regeln im Erkennungsmodus ab und aktiviere die Prävention. Ein privater Deployment-Runner braucht einen eigenen Netzpfad und DNS für SCM.'),
            limit=L('One region remains','Eine Region bleibt'),limitText=L('Use at least two active instances across zones on a supported P1v3 scale unit. A full region outage still affects both apps. Before scaling, share durable Data Protection keys and a distributed token cache across replicas of each app. Keep A and B isolated. The current pilot only stores this state in memory.','Aktiviere Zonenredundanz auf einer unterstützten P1v3-Skalierungseinheit mit mindestens zwei aktiven Instanzen über Zonen. Ein Regionsausfall trifft weiterhin beide Apps. Vor dem Skalieren brauchen die Replikate jeder App dauerhafte gemeinsame Data-Protection-Schlüssel und einen verteilten Token-Cache. A und B bleiben getrennt. Der Pilot hält diesen Zustand nur im Arbeitsspeicher.'),
            cost=L('Highest operating cost','Höchster Betriebsaufwand'),costText=L('Budget for Front Door Premium, at least two P1v3 instances, private deployment connectivity, key and cache storage, diagnostics, requests and data transfer. The Premium base fee includes its WAF and origin Private Link features.','Rechne mit Front Door Premium, mindestens zwei P1v3-Instanzen, privater Deployment-Anbindung, Schlüssel- und Cache-Speicher, Diagnostik, Anfragen und Datentransfer. WAF und Private Link zum Ursprung sind im Premium-Grundpreis enthalten.'),
            ops=L('A private deployment path and shared per-app session state are prerequisites.','Privater Deployment-Zugang und gemeinsamer Sitzungszustand je App sind Voraussetzungen.'),
            riskLines=[L('Regional failure remains possible','Regionsausfall weiterhin möglich'),L('Private SCM and shared state required','Privates SCM und geteilter Zustand nötig')],costLines=[L('Premium + 2 or more P1v3 instances','Premium + mindestens 2 × P1v3'),L('Private operations, cache and logs','Privater Betrieb, Cache und Logs')])
    ]

def heading(label,title,sub,accent):
    return box(0,0,1600,1000,'#edf2f6',r=0)+box(0,0,1600,210,'url(#header)',r=0)+box(1030,0,570,210,'url(#grid)',r=0)+tag(62,58,'FRANK.CLOUD   /   AUTHGUIDANCE   /   AZURE','#a1e5d7')+t(62,131,title,54,white,700,'letter-spacing="-2"')+t(63,178,sub,22,'#d7e5f4')+t(1537,58,label,16,'#deecff',700,'text-anchor="end" letter-spacing="2"')+prism(1370,123,1.10,accent,'#263f67','#9fbde5')+prism(1370,99,1.10,accent,'#376189','#a9e3da')

def plate(row,de):
    L=lambda en,ge:ge if de else en
    c=row['color'];s=heading(row['status'],row['name'],row['subtitle'],c)
    s+=tag(62,272,L('TRAFFIC FROM THE BROWSER','WEG DER ANFRAGE'),muted)
    # One edge with two explicit routes. Each origin applies its own boundary check.
    for x,w,title,sub,kind in [(60,188,'Browser','HTTPS','web'),(302,345,row['edge'],row['edgeSub'],'cloud'),(703,300,row['guard'],row['guardSub'],'policy')]:
        s+=box(x,335,w,190,white,'#c7d4e4')+glyph(kind,x+21,358,c,1.2)+t(x+21,453,title,26,ink,700,'letter-spacing="-.5"')+t(x+21,489,sub,19,muted)
    s+=arrow(251,428,295,428,c)+arrow(650,428,696,428,c)
    s+=path('M1007 429h34 M1041 382v97',c)+arrow(1041,382,1079,382,c)+arrow(1041,479,1079,479,c)
    s+=box(1087,279,453,309,'#e1e9f4','#bacbdc')+tag(1110,314,row['host'].upper(),c)
    for y,letter,name,color in [(340,'A',L('Method guide','Methodencheck'),blue),(437,'B',L('Access test','Zugriffstest'),violet)]:
        s+=box(1110,y,404,76,white,r=12)+g['mark'](1145,y+37,letter,color)+t(1180,y+44,name,25,ink,700)
    s+=t(1110,554,row['hostSub'],19,muted)
    s+=tag(62,646,L('BOUNDARIES','EINSCHRÄNKUNGEN'),c)+tag(831,646,L('COST DRIVERS','KOSTENTREIBER'),c)+path('M785 630v142','#c0d0df',1)
    for x,lines in [(60,row['riskLines']),(830,row['costLines'])]:
        for i,v in enumerate(lines):s+=t(x,702+i*40,v,27 if len(v)<40 else 25,ink,700 if i==0 else 400)
    s+=box(60,816,1480,100,'#172a46')+tag(88,849,L('OPERATIONS','BETRIEB'),'#a3ebd7')+t(88,889,row['ops'],23,white,500)
    return s+t(62,971,'FRANK.CLOUD   /   AZURE APP SERVICE',15,muted,700)+t(1538,971,row['status'],15,muted,700,'text-anchor="end"')

def comparison(rr,de):
    L=lambda en,ge:ge if de else en
    title=L('Three ways to host the same two apps','Drei Wege für dieselben zwei Apps')
    sub=L('The hosting choice changes how requests reach the apps. The sign-in policies stay the same.','Das Hosting bestimmt den Weg zur App. Die Anmelderichtlinien bleiben in allen drei Varianten gleich.')
    s=heading('01 — 03',title,sub,blue)
    for x,label in [(60,L('VARIANT','VARIANTE')),(455,L('ENTRY AND ORIGIN','ZUGANG UND URSPRUNG')),(1042,L('LIMIT TO PLAN FOR','WICHTIGSTE GRENZE'))]:s+=tag(x,274,label)
    for i,r in enumerate(rr):
        y=310+i*177;c=r['color'];s+=box(60,y,1480,149,white,'#cbd7e3',16)+box(60,y+22,6,104,c,r=3)+tag(84,y+43,r['status'],c)+t(84,y+96,r['name'],33,ink,700,'letter-spacing="-1"')
        s+=glyph('cloud',455,y+26,c,.81)+t(496,y+51,r['edge'],25,ink,700)+t(456,y+100,r['short'],22,muted)
        s+=path(f'M1003 {y+19}v112','#cbd7e3',1)
        for j,v in enumerate(r['riskLines']):s+=t(1042,y+54+44*j,v,21,ink,700 if j==0 else 400)
    s+=box(60,865,1480,76,'#172a46')+t(86,913,L('Identity in all three designs: A checks registrations with MFA. B tests phishing-resistant MFA.','Identität in allen Varianten · A zeigt eigene Methoden nach MFA. B prüft phishingresistente MFA.'),24,white,500)
    return title,sub,s

def hosting_choices(de):
    L=lambda en,ge:ge if de else en
    fields=[
        ("users",L("People in this wave","Personen in dieser Welle"),250,1,10000000),
        ("minutes",L("Window in minutes","Zeitfenster in Minuten"),15,1,10080),
        ("repeats",L("Full journeys repeated (%)","Wiederholte vollständige Tests (%)"),10,0,100)
    ]
    content=f'<section class="section" id="waves"><h2>{L("Size the enrollment wave","Wie groß ist die Rollout-Welle?")}</h2><p>{L("Count people who will sign in during the same window. A 20-person identity team and a 20,000-person employer can have the same ten-person pilot. Sensitive admin accounts can justify private origins even at very low traffic.","Zähle die Personen, die sich im selben Zeitfenster anmelden. Ein Team mit 20 Personen und ein Konzern mit 20.000 Beschäftigten können beide mit zehn Personen starten. Kritische Adminkonten können private Ursprünge auch bei geringer Last rechtfertigen.")}</p><form id="wave-inputs">'
    for name,label,value,minimum,maximum in fields:
        content+=f'<label>{label}<input type="number" name="{name}" value="{value}" min="{minimum}" max="{maximum}" step="1" required></label>'
    content+=f'</form><output id="wave-result" aria-live="polite"></output><p>{L("The estimate assumes one visit to A and one to B per person. Repeats restart the whole journey. This is a window average. Bursts, static asset traffic and Graph requests need separate measurement. Load-test a representative wave before choosing instance count. Watch latency, errors, Graph throttling and worker capacity.","Die Schätzung rechnet mit je einem Besuch in A und B. Wiederholungen durchlaufen beide Apps erneut. Das Ergebnis ist ein Mittelwert über das Zeitfenster. Lastspitzen, Bildabrufe und Graph-Aufrufe werden separat gemessen. Teste eine repräsentative Welle vor der Wahl der Instanzzahl und beobachte Latenz, Fehler, Graph-Drosselung und Worker-Auslastung.")}</p></section>'
    content+=f'<section class="section" id="webspace"><h2>{L("Can I use ordinary web hosting?","Reicht normaler Webspace?")}</h2><p>{L("Yes. Upload the static ZIP to an HTTPS directory. The guides, images, fictional accounts and evidence review run in the browser. The package includes no client secret and makes no live Graph calls. Visitors can follow a link to the separately hosted A and B apps.","Ja. Lade das statische ZIP in ein HTTPS-Verzeichnis. Anleitungen, Bilder, fiktive Konten und Nachweisprüfung laufen im Browser. Das Paket enthält kein Client-Secret und ruft Graph für Besucher nicht auf. Ein Link kann zu den separat betriebenen Apps A und B führen.")}</p><p>{L("Personal results require authentication and authorized access to Graph. In our Azure deployment each backend uses its managed identity as a federated client credential. A confidential backend on a conventional host can instead use a certificate or a server-side secret kept outside the public directory. A client ID is public. A browser SPA using authorization code with PKCE is also possible, but protecting a server resource still requires token validation and correctly targeted policies.","Für persönliche Ergebnisse braucht es Anmeldung und berechtigten Graph-Zugriff. In Azure nutzt jedes Backend seine Managed Identity als föderierte Anmeldeinformation. Ein vertrauliches Backend auf einem anderen Hoster kann ein Zertifikat oder ein serverseitiges Secret außerhalb des Webroots verwenden. Die Client-ID ist öffentlich. Eine Browser-SPA mit Authorization Code und PKCE ist ebenfalls möglich. Zum Schutz einer Serverressource gehören Tokenprüfung und passende Zielrichtlinien.")}</p><p><a href="https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.3.0/authguidance-static.zip">{L("Download for static hosting","ZIP für statisches Hosting")} ↓</a> · <a href="https://learn.microsoft.com/en-us/entra/msidweb/authentication/certificateless">Microsoft Identity Web</a></p><p>{L("The USB source supplied the single-app and optional Front Door Bicep templates. The two-app F1 template was added for the frank.cloud pilot. A second sanitized build kit describes a two-origin Standard edge, P1v3 compute and private Blob and Key Vault endpoints. Medium and Best are separate reference designs.","Vom USB-Stick stammen die Bicep-Vorlagen für eine App und die optionale Front Door. Das F1-Template für zwei Apps entstand für frank.cloud. Ein zweites, bereinigtes Build-Paket beschreibt zwei Ursprünge hinter einer Standard-Edge, P1v3-Worker sowie private Blob- und Key-Vault-Endpunkte. Medium und Best sind separate Referenzentwürfe.")}</p></section>'
    return content

def page(rr,lang):
    de=lang=='de';L=lambda en,ge:ge if de else en
    label=L('Azure hosting options','Azure-Hosting im Vergleich')
    basename='de.html' if de else 'index.html'
    altlang='en' if de else 'de';s=f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>{label} · frank.cloud</title><link rel="icon" href="../mark.svg"><link rel="stylesheet" href="gallery.css"><script src="hosting-wave.js" defer></script></head><body><a class="skip" href="#main">{L("Skip to content","Zum Inhalt")}</a><header><div class="wrap mast"><div class="tagline"><a class="brand" href="../../index.html">frank<i>.</i>cloud</a><span>Authguidance</span></div><nav class="links"><a href="{basename}">{L("Gallery","Galerie")}</a><a href="hosting-{altlang}.html" lang="{altlang}">{L("Deutsch","English")}</a></nav></div></header><main class="wrap" id="main"><section class="section"><p class="kicker">Azure App Service / Front Door</p><h1>{label}</h1><p class="intro">{L("One live pilot, two proposed designs. Compare the public endpoint, the private path to the origin and the failure each design can tolerate.","Ein laufender Pilot, zwei Entwürfe. Vergleiche den öffentlichen Einstieg, den Weg zur App und die Ausfälle, die jede Variante verkraftet.")}</p><nav class="local" aria-label="{label}">'''
    for r in rr:s+=f'<a href="#{r["id"]}">{r["name"]}</a>'
    s+=f'<a href="architecture-{lang}.html#compare">{L("Comparison diagram","Vergleichsgrafik")} ↗</a><a href="#waves">{L("Wave size","Wellengröße")}</a><a href="#webspace">Webspace</a><a href="architecture-{lang}.html#rebuild">{L("Original build diagram","Diagramm des Original-Rebuilds")}</a></nav></section>'
    for i,r in enumerate(rr):
        fig=f'../blueprints/{r["id"]}-{lang}'
        s+=f'<section class="section hosting-tier" id="{r["id"]}"><p class="kicker">0{i+1} / {r["status"]}</p><h2>{r["name"]}</h2><p class="intro">{r["subtitle"]}</p><div class="hosting-layout"><figure><a href="architecture-{lang}.html#{r["id"]}"><img width="1600" height="1000" loading="lazy" src="{fig}.webp" alt="{E(r["edge"]+" → "+r["guard"]+" → "+r["host"]+" / App A + B")}"></a><figcaption><a href="{fig}.webp">{L("Full-size drawing","Zeichnung vergrößern")} ↗</a> · <a href="{fig}.svg" download>SVG ↓</a></figcaption></figure><div>'
        for k in ('gain','limit','cost'):s+=f'<h3>{r[k]}</h3><p>{r[k+"Text"]}</p>'
        s+='</div></div></section>'
    s+=hosting_choices(de)
    s+=f'<section class="section"><p class="kicker">Microsoft Entra ID</p><h2>{L("What stays the same","Was gleich bleibt")}</h2><p class="intro">{L("Two registrations, two Conditional Access policies. A requires MFA, and only A requests delegated UserAuthenticationMethod.Read for the signed-in account. B requires phishing-resistant MFA. The comparison plan is report-only. Keep each app’s callbacks and sessions separate and disable edge caching for sign-in, callbacks and account data.","Zwei Registrierungen und zwei Conditional-Access-Richtlinien. A verlangt MFA und liest als einzige App mit UserAuthenticationMethod.Read die Methoden des angemeldeten Kontos. B verlangt phishingresistente MFA. Der Vergleichsplan läuft im Berichtsmodus. Halte die Rücksprungadressen und Sitzungen je App getrennt. Deaktiviere das Edge-Caching für Anmeldung, Rücksprünge und Kontodaten.")}</p><p class="intro">{L("Only F1 is deployed. The repository’s edge template covers a single origin. The proposed pair needs two routes, two origins and matching callbacks. Configure WAF associations, diagnostics and the deployment path separately. The multi-instance design also requires changes to the pilot application.","Nur F1 ist bereitgestellt. Die Edge-Vorlage im Repository beschreibt einen Ursprung. Die vorgeschlagenen Varianten brauchen zwei Routen, zwei Ursprünge und passende Rücksprungadressen. WAF-Zuordnungen, Diagnostik und Deployment-Zugang werden separat konfiguriert. Für mehrere Instanzen braucht auch die Pilotanwendung Anpassungen.")}</p></section><section class="section"><p class="kicker">Microsoft Learn / Azure</p><h2>{L("Sources and pricing","Quellen und Preise")}</h2><ul>'
    for name,url in sources:s+=f'<li><a href="{url}">{name}</a></li>'
    return s+f'</ul></section></main><footer><div class="wrap foot"><span>frank.cloud / Authguidance</span><a href="{basename}">{L("Image gallery","Bildergalerie")}</a></div></footer></body></html>\n'

for lang in ('de','en'):
    de=lang=='de';rr=rows(de)
    for r in rr:
        name='hosting-'+r['id'];(out/f'{name}-{lang}.svg').write_text(document(name,lang,r['name'],r['subtitle']+' '+r['ops'],plate(r,de)))
    title,sub,s=comparison(rr,de)
    (out/f'hosting-options-{lang}.svg').write_text(document('hosting-options',lang,title,sub,s))
    (root/f'assets/visuals/hosting-{lang}.html').write_text(page(rr,lang))
