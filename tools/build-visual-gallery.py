"""Generate offline-friendly English gallery pages from the public art catalog."""
from pathlib import Path
import json
from html import escape as E

root=Path(__file__).resolve().parents[1]
folder=root/'assets/visuals'
items=json.loads((folder/'catalog.json').read_text())
package='https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.5.0/authguidance-visuals.zip'
check='../../checker.html'
hero='Authentication in pictures'
images='Method cards'
arch='Entra and Azure architecture'
more='Other methods and recovery'
nav=f'<a href="#methods">{images}</a><a href="#architecture">{arch}</a><a href="#more">{more}</a>'
html=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>{hero} · frank.cloud</title><link rel="icon" href="../mark.svg"><link rel="stylesheet" href="gallery.css"></head><body>
<a class="skip" href="#main">Skip to content</a><header><div class="wrap mast"><div class="tagline"><a class="brand" href="../../index.html">frank<i>.</i>cloud</a><span>Authguidance</span></div><nav class="links" aria-label="Navigation"><a href="{check}">Checker</a><a href="../../azure.html">Azure</a></nav></div></header>
<main id="main" class="wrap"><section class="hero"><div class="hero-copy"><p class="kicker">Microsoft Entra ID  /  Authguidance</p><h1>{hero}</h1><p class="lead">See how four phishing-resistant methods work, then follow a sign-in through Entra and the two Azure web apps.</p><div class="actions"><a class="cta" href="{package}">Download the image pack ↓</a><a class="link-light" href="#architecture">{arch} ↓</a></div></div><div class="hero-art"><img src="../architecture/azure-studio.webp" alt="Concept model of two workloads on one shared base." fetchpriority="high"></div></section>
<nav class="local" aria-label="On this page">{nav}</nav><section id="methods" class="section"><p class="kicker">01 / Microsoft Entra ID</p><h2>{images}</h2><p class="intro">Each sheet explains local verification, the credential and eligibility for the built-in strength or the example restricted to approved hardware models.</p><div class="method-grid">"""
compact='https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.5.0/authguidance-methods.zip'
sheetitems=[(m['id'],m['title']["en"],m['caption']["en"],f'../method-cards/{m["id"]}-en',880) for m in items[:4]]
sheetitems.append(('overview','Four sign-in methods','Windows Hello for Business, macOS Platform SSO with Secure Enclave, a mobile Authenticator passkey and a FIDO2 security key.',f'four-methods-en',1024))
for k,title,caption,asset,height in sheetitems:
    dst=folder/f'sheet-{k}-en.html'
    home='index.html'
    dl='Download image'
    content=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>{E(title)} · frank.cloud</title><link rel="icon" href="../mark.svg"><link rel="stylesheet" href="gallery.css"></head><body><header><div class="wrap mast"><div class="tagline"><a class="brand" href="../../index.html">frank<i>.</i>cloud</a><span>Authguidance</span></div><nav class="links"><a href="{home}#methods">Gallery</a></nav></div></header><main class="wrap sheet-view"><p class="kicker">{images}</p><h1>{E(title)}</h1><p>{E(caption)}</p><figure><img src="{asset}.webp" width="1440" height="{height}" alt="{E(title+' · '+caption)}"></figure><p class="actions"><a href="{asset}.webp" download>{dl} (WebP) ↓</a><a href="{asset}.svg" download>SVG ↓</a><a href="{compact}">All four sheets (ZIP) ↓</a></p></main></body></html>\n'''
    dst.write_text(content)
jump=f'<p class="actions"><a href="{compact}">Download just these four methods ↓</a><a href="sheet-overview-en.html">Open the overview ↗</a><a href="four-methods-en.svg" download>Overview SVG ↓</a></p>'
html=html.replace('<div class="method-grid">',jump+'<div class="method-grid">')
for i,m in enumerate(items[:4],1):
    k=m['id'];title=E(m['title']["en"]);art=f'../method-cards/{k}-en';pic=f'../methods/{k}.webp'
    html+=f"""<article class="tile"><a href="sheet-{k}-en.html" aria-label="Open method sheet · {title}"><img width="1536" height="1024" src="{pic}" alt="{E(m['alt']["en"])}"></a><div class="copy"><span class="meta">PRA  /  0{i}</span><h3>{title}</h3><p>{E(m['caption']["en"])}</p><div class="actions"><a href="sheet-{k}-en.html">Method sheet ↗</a><a href="{art}.svg" download>SVG ↓</a><a href="{pic}" download>Photo ↓</a></div></div></article>"""
html+=f'</div></section><section id="architecture" class="section"><p class="kicker">02 / Azure &amp; Entra</p><h2>{arch}</h2><p class="intro">Follow the sign-in and hosting paths. The diagram collection also shows the original build and both proposed edge designs.</p><div class="architecture-grid">'
compare_label='Compare Free F1, Medium Security and Best Security'
html=html.replace('<div class="architecture-grid">', f'<p class="actions"><a href="architecture-en.html">All six diagrams with Microsoft product icons ↗</a><a href="hosting-en.html">{compare_label} ↗</a></p><div class="architecture-grid">')
for filename,title,caption in [('access','The sign-in path','App A reads your own registrations with delegated Graph access. App B tests the stronger policy. The plan rules run in report-only mode.'),('f1','Hosting and federation','One Free F1 plan, two Linux sites and a separate managed identity trusted by each Entra app registration.')]:
    href=f'../blueprints/{filename}-en.svg'
    preview=f'../blueprints/{filename}-en.webp'
    html+=f'<article class="drawing"><a href="architecture-en.html#{filename}" aria-label="{title}"><img width="1600" height="1000" loading="lazy" src="{preview}" alt="{caption}"></a><div class="copy"><h3>{title}</h3><p>{caption}</p><div class="actions"><a href="{preview}">Full size ↗</a><a href="{href}" download>SVG ↓</a></div></div></article>'
html+=f'</div></section><section id="more" class="section"><p class="kicker">03 / Method inventory</p><h2>{more}</h2><p class="intro">These records do not establish a phishing-resistant credential. The illustrations describe the method families supported by the guide. Unrecognised records stay unclassified.</p><div class="other-grid">'
for m in items[4:]:
    pic=f'../methods/{m["id"]}.webp';title=E(m['title']["en"]);group='Setup or recovery' if m['group']=='recovery' else 'Other sign-in method'
    html+=f'<article class="other"><img loading="lazy" width="77" height="77" src="{pic}" alt="{E(m["alt"]["en"])}"><div class="copy"><small class="meta">{group}</small><h3>{title}</h3><p>{E(m["caption"]["en"])}</p><a download href="{pic}">Download photo ↓</a></div></article>'
note='AI-generated illustrative images. Device shapes and screens are examples. No personal sign-in data is shown.'
html+=f'</div><p class="fine">{note}</p></section></main><footer><div class="wrap foot"><span>frank.cloud  /  Authguidance</span><div class="links"><a href="{package}">ZIP ↓</a><a href="https://github.com/FiraSenax/frank-auth-guidance/blob/main/docs/visuals/README.md">Image credits and sources</a></div></div></footer></body></html>\n'
editions = [
    ('touch.webp','Original USB edition','First editorial key photograph.'),
    ('key-study.webp','Glass studio series','Hardware study on illuminated glass.'),
    ('prism-key.webp','Prism series','Security key and coloured light trails.'),
    ('methods/key.webp','Method photography','One photograph for each method family.'),
    ('rollout/cover.webp','Rollout rehearsal','A laptop, phone and key on a graphite desk.'),
    ('rollout/workplace.webp','Workplace cover','The same decision at an employee’s desk.')
]
edition_html=f'<section class="section" id="editions"><h2>Image editions</h2><p class="intro">Use these editions of the frank.cloud artwork for your own guide. The rollout pack includes all seven new original illustrations.</p><div class="edition-grid">'
for asset,title,desc in editions:
    edition_html+=f'<figure><img src="../{asset}" width="1536" height="1024" loading="lazy" alt="{E(desc)}"><figcaption><strong>{E(title)}</strong> · <a href="../{asset}" download>WebP ↓</a></figcaption></figure>'
edition_html+='</div><p><a href="https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.5.0/authguidance-rollout-images.zip">'+'Download the seven rollout illustrations'+' ↓</a></p></section>'
html=html.replace('</main>',edition_html+'</main>').replace('</nav><section id="methods"',f'<a href="#editions">Image editions</a></nav><section id="methods"')
(folder/('index.html')).write_text(html)
