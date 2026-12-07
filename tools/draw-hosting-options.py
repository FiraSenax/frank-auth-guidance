"""Rebuild the Azure hosting comparison, individual plates and accessible guide."""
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

def rows():
    return [
       dict(id='f1', name='Pilot · Free F1',status='BUILD KIT',color=blue,short='Public Azure hostnames',
            subtitle='Two public Azure hostnames share a free Linux plan in West Europe.',
            edge='Direct HTTPS',edgeSub='Azure hostname',guard='Public origin',guardSub='No Front Door or WAF',host='Linux Free F1',hostSub='Shared compute',
            gain='Protected account views',gainText='App A requires MFA to show the signed-in user’s registrations. App B requires phishing-resistant MFA. Anonymous visitors can open the static guide.',
            limit='No uptime guarantee',limitText='Free F1 has no SLA or Always On. The CPU allowance is 60 minutes per app per day. A cold start can delay sign-in and an exhausted quota can interrupt the pilot. Microsoft does not support production workloads on this tier.',
            cost='Free hosting',costText='The F1 plan carries no compute charge. Conditional Access still requires suitable Entra user licences such as P1. There is no separate edge bill.',
            ops='One region. A process restart ends the local session.',
            riskLines=['No SLA or Always On','60 CPU minutes per app per day'],costLines=['Free App Service hosting','Entra licensing is separate']),
       dict(id='medium',name='Medium Security',status='PROPOSED',color=teal,short='Restricted public origin',
            subtitle='One Front Door Standard profile routes two hostnames to their corresponding apps.',
            edge='Front Door Standard',edgeSub='Custom WAF rules',guard='Origin filter',guardSub='Service tag + profile ID',host='App Service B1',hostSub='One dedicated worker',
            gain='One permitted entry path',gainText='Attach custom WAF and rate-limit rules to both routes. On each public origin allow AzureFrontDoor.Backend only together with the matching X-Azure-FDID. Deny every other request. Restrict the SCM publishing endpoint separately.',
            limit='Rules need an owner',limitText='The origins retain public endpoints. A configuration error can reopen them. Standard has no managed WAF rule sets and no Private Link to these origins. The single B1 worker in this design remains a point of failure for both apps.',
            cost='Edge plus dedicated compute',costText='Budget for one B1 plan, Front Door Standard, WAF usage, requests, data transfer and diagnostic logs. The design has one region and one worker.',
            ops='Accept only edge traffic on both origins. Restrict SCM independently.',
            riskLines=['Public origin needs both filters','One worker, no managed WAF rules'],costLines=['B1 + Front Door Standard','WAF, traffic and logs']),
       dict(id='best',name='Best Security',status='PROPOSED',color=violet,short='Private app origins',
            subtitle='Two private app origins and zone-redundant compute provide the strongest isolation of these three options.',
            edge='Front Door Premium',edgeSub='Managed WAF · prevention',guard='Private Link',guardSub='Public access disabled',host='App Service P1v3',hostSub='At least two instances',
            gain='Private path to both origins',gainText='Approve Private Link separately for A and B, disable public network access on both sites, and associate a managed WAF policy with both routes. Tune in detection mode before enabling prevention. A private publishing runner needs its own network path and DNS for SCM.',
            limit='One region remains',limitText='Use at least two active instances across zones on a supported P1v3 scale unit. A full region outage still affects both apps. Before scaling, share durable Data Protection keys and a distributed token cache across replicas of each app. Keep A and B isolated. The starter app stores this state in memory.',
            cost='Highest operating cost',costText='Budget for Front Door Premium, at least two P1v3 instances, private deployment connectivity, key and cache storage, diagnostics, requests and data transfer. The Premium base fee includes its WAF and origin Private Link features.',
            ops='A private deployment path and shared per-app session state are prerequisites.',
            riskLines=['Regional failure remains possible','Private SCM and shared state required'],costLines=['Premium + 2 or more P1v3 instances','Private operations, cache and logs'])
    ]

def heading(label,title,sub,accent):
    return box(0,0,1600,1000,'#edf2f6',r=0)+box(0,0,1600,210,'url(#header)',r=0)+box(1030,0,570,210,'url(#grid)',r=0)+tag(62,58,'FRANK.CLOUD   /   AUTHGUIDANCE   /   AZURE','#a1e5d7')+t(62,131,title,54,white,700,'letter-spacing="-2"')+t(63,178,sub,22,'#d7e5f4')+t(1537,58,label,16,'#deecff',700,'text-anchor="end" letter-spacing="2"')+prism(1370,123,1.10,accent,'#263f67','#9fbde5')+prism(1370,99,1.10,accent,'#376189','#a9e3da')

def plate(row):
    c=row['color'];s=heading(row['status'],row['name'],row['subtitle'],c)
    s+=tag(62,272,'TRAFFIC FROM THE BROWSER',muted)
    # One edge with two explicit routes. Each origin applies its own boundary check.
    for x,w,title,sub,kind in [(60,188,'Browser','HTTPS','web'),(302,345,row['edge'],row['edgeSub'],'cloud'),(703,300,row['guard'],row['guardSub'],'policy')]:
        s+=box(x,335,w,190,white,'#c7d4e4')+glyph(kind,x+21,358,c,1.2)+t(x+21,453,title,26,ink,700,'letter-spacing="-.5"')+t(x+21,489,sub,19,muted)
    s+=arrow(251,428,295,428,c)+arrow(650,428,696,428,c)
    s+=path('M1007 429h34 M1041 382v97',c)+arrow(1041,382,1079,382,c)+arrow(1041,479,1079,479,c)
    s+=box(1087,279,453,309,'#e1e9f4','#bacbdc')+tag(1110,314,row['host'].upper(),c)
    for y,letter,name,color in [(340,'A','Method guide',blue),(437,'B','Access test',violet)]:
        s+=box(1110,y,404,76,white,r=12)+g['mark'](1145,y+37,letter,color)+t(1180,y+44,name,25,ink,700)
    s+=t(1110,554,row['hostSub'],19,muted)
    s+=tag(62,646,'BOUNDARIES',c)+tag(831,646,'COST DRIVERS',c)+path('M785 630v142','#c0d0df',1)
    for x,lines in [(60,row['riskLines']),(830,row['costLines'])]:
        for i,v in enumerate(lines):s+=t(x,702+i*40,v,27 if len(v)<40 else 25,ink,700 if i==0 else 400)
    s+=box(60,816,1480,100,'#172a46')+tag(88,849,'OPERATIONS','#a3ebd7')+t(88,889,row['ops'],23,white,500)
    return s+t(62,971,'FRANK.CLOUD   /   AZURE APP SERVICE',15,muted,700)+t(1538,971,row['status'],15,muted,700,'text-anchor="end"')

def comparison(rr):
    title='Three ways to host the same two apps'
    sub='The hosting choice changes how requests reach the apps. The sign-in policies stay the same.'
    s=heading('01 — 03',title,sub,blue)
    for x,label in [(60,'VARIANT'),(455,'ENTRY AND ORIGIN'),(1042,'LIMIT TO PLAN FOR')]:s+=tag(x,274,label)
    for i,r in enumerate(rr):
        y=310+i*177;c=r['color'];s+=box(60,y,1480,149,white,'#cbd7e3',16)+box(60,y+22,6,104,c,r=3)+tag(84,y+43,r['status'],c)+t(84,y+96,r['name'],33,ink,700,'letter-spacing="-1"')
        s+=glyph('cloud',455,y+26,c,.81)+t(496,y+51,r['edge'],25,ink,700)+t(456,y+100,r['short'],22,muted)
        s+=path(f'M1003 {y+19}v112','#cbd7e3',1)
        for j,v in enumerate(r['riskLines']):s+=t(1042,y+54+44*j,v,21,ink,700 if j==0 else 400)
    s+=box(60,865,1480,76,'#172a46')+t(86,913,'Identity in all three designs: A checks registrations with MFA. B tests phishing-resistant MFA.',24,white,500)
    return title,sub,s

def hosting_choices():
    fields=[
        ("users","People in this wave",250,1,10000000),
        ("minutes","Window in minutes",15,1,10080),
        ("repeats","Full journeys repeated (%)",10,0,100)
    ]
    content=f'<section class="section" id="waves"><h2>Size the enrollment wave</h2><p>Count people who will sign in during the same window. A 20-person identity team and a 20,000-person employer can have the same ten-person pilot. Sensitive admin accounts can justify private origins even at very low traffic.</p><form id="wave-inputs">'
    for name,label,value,minimum,maximum in fields:
        content+=f'<label>{label}<input type="number" name="{name}" value="{value}" min="{minimum}" max="{maximum}" step="1" required></label>'
    content+=f'</form><output id="wave-result" aria-live="polite"></output><p>The estimate assumes one visit to A and one to B per person. Repeats restart the whole journey. This is a window average. Bursts, static asset traffic and Graph requests need separate measurement. Load-test a representative wave before choosing instance count. Watch latency, errors, Graph throttling and worker capacity.</p></section>'
    content+=f'<section class="section" id="webspace"><h2>Can I use ordinary web hosting?</h2><p>Yes. Upload the static ZIP to an HTTPS directory. The guides, images, fictional accounts and evidence review run in the browser. The package includes no client secret and makes no live Graph calls. Readers can deploy the optional pair in their own tenant for real sign-ins.</p><p>Personal results require authentication and authorized access to Graph. In our Azure deployment each backend uses its managed identity as a federated client credential. A confidential backend on a conventional host can instead use a certificate or a server-side secret kept outside the public directory. A client ID is public. A browser SPA using authorization code with PKCE is also possible, but protecting a server resource still requires token validation and correctly targeted policies.</p><p><a href="https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.5.0/authguidance-static.zip">Download for static hosting ↓</a> · <a href="https://learn.microsoft.com/en-us/entra/msidweb/authentication/certificateless">Microsoft Identity Web</a></p><p>The USB source supplied the single-app and optional Front Door Bicep templates. The two-app F1 template was added for the frank.cloud pilot. A second sanitized build kit describes a two-origin Standard edge, P1v3 compute and private Blob and Key Vault endpoints. Medium and Best are separate reference designs.</p></section>'
    return content

def page(rr):
    label='Azure hosting options'
    basename='index.html'
    s=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>{label} · frank.cloud</title><link rel="icon" href="../mark.svg"><link rel="stylesheet" href="gallery.css"><script src="hosting-wave.js" defer></script></head><body><a class="skip" href="#main">Skip to content</a><header><div class="wrap mast"><div class="tagline"><a class="brand" href="../../index.html">frank<i>.</i>cloud</a><span>Authguidance</span></div><nav class="links"><a href="{basename}">Gallery</a></nav></div></header><main class="wrap" id="main"><section class="section"><p class="kicker">Azure App Service / Front Door</p><h1>{label}</h1><p class="intro">Compare the F1 template and two larger designs. Compare the public endpoint, the private path to the origin and the failure each design can tolerate.</p><nav class="local" aria-label="{label}">'''
    for r in rr:s+=f'<a href="#{r["id"]}">{r["name"]}</a>'
    s+=f'<a href="architecture-en.html#compare">Comparison diagram ↗</a><a href="#waves">Wave size</a><a href="#webspace">Webspace</a><a href="architecture-en.html#rebuild">Original build diagram</a></nav></section>'
    for i,r in enumerate(rr):
        fig=f'../blueprints/{r["id"]}-en'
        s+=f'<section class="section hosting-tier" id="{r["id"]}"><p class="kicker">0{i+1} / {r["status"]}</p><h2>{r["name"]}</h2><p class="intro">{r["subtitle"]}</p><div class="hosting-layout"><figure><a href="architecture-en.html#{r["id"]}"><img width="1600" height="1000" loading="lazy" src="{fig}.webp" alt="{E(r["edge"]+" → "+r["guard"]+" → "+r["host"]+" / App A + B")}"></a><figcaption><a href="{fig}.webp">Full-size drawing ↗</a> · <a href="{fig}.svg" download>SVG ↓</a></figcaption></figure><div>'
        for k in ('gain','limit','cost'):s+=f'<h3>{r[k]}</h3><p>{r[k+"Text"]}</p>'
        s+='</div></div></section>'
    s+=hosting_choices()
    s+=f'<section class="section"><p class="kicker">Microsoft Entra ID</p><h2>What stays the same</h2><p class="intro">Two registrations, two Conditional Access policies. A requires MFA, and only A requests delegated UserAuthenticationMethod.Read for the signed-in account. B requires phishing-resistant MFA. The comparison plan is report-only. Keep each app’s callbacks and sessions separate and disable edge caching for sign-in, callbacks and account data.</p><p class="intro">The kit includes a two-app F1 template. The repository’s edge template covers a single origin. The proposed pair needs two routes, two origins and matching callbacks. Configure WAF associations, diagnostics and the deployment path separately. The multi-instance design also requires changes to the pilot application.</p></section><section class="section"><p class="kicker">Microsoft Learn / Azure</p><h2>Sources and pricing</h2><ul>'
    for name,url in sources:s+=f'<li><a href="{url}">{name}</a></li>'
    return s+f'</ul></section></main><footer><div class="wrap foot"><span>frank.cloud / Authguidance</span><a href="{basename}">Image gallery</a></div></footer></body></html>\n'

rr=rows()
for r in rr:
    name='hosting-'+r['id'];(out/f'{name}-en.svg').write_text(document(name,r['name'],r['subtitle']+' '+r['ops'],plate(r)))
title,sub,s=comparison(rr)
(out/f'hosting-options-en.svg').write_text(document('hosting-options',title,sub,s))
(root/f'assets/visuals/hosting-en.html').write_text(page(rr))
