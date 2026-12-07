"""Generate offline-friendly DE and EN gallery pages from the public art catalog."""
from pathlib import Path
import json
from html import escape as E

root=Path(__file__).resolve().parents[1]
folder=root/'assets/visuals'
items=json.loads((folder/'catalog.json').read_text())
package='https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.3.0/authguidance-visuals.zip'
for lang in ('de','en'):
    de=lang=='de'
    pick=lambda en,ge:ge if de else en
    altlang,alturl=('English','index.html') if de else ('Deutsch','de.html')
    check='../../checker.html'+('?lang=de' if de else '')
    hero=pick('Authentication in pictures','Anmeldung in Bildern')
    images=pick('Method cards','Methodenkarten')
    arch=pick('Entra and Azure architecture','Entra- und Azure-Architektur')
    more=pick('Other methods and recovery','Weitere Methoden und Wiederherstellung')
    nav=f'<a href="#methods">{images}</a><a href="#architecture">{arch}</a><a href="#more">{more}</a>'
    html=f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>{hero} · frank.cloud</title><link rel="icon" href="../mark.svg"><link rel="stylesheet" href="gallery.css"></head><body>
<a class="skip" href="#main">{pick('Skip to content','Zum Inhalt')}</a><header><div class="wrap mast"><div class="tagline"><a class="brand" href="../../index.html">frank<i>.</i>cloud</a><span>Authguidance</span></div><nav class="links" aria-label="{pick('Navigation','Navigation')}"><a href="{check}">Checker</a><a href="../../azure.html">Azure</a><a class="lang" href="{alturl}" lang="{pick('de','en')}">{altlang}</a></nav></div></header>
<main id="main" class="wrap"><section class="hero"><div class="hero-copy"><p class="kicker">Microsoft Entra ID  /  Authguidance</p><h1>{hero}</h1><p class="lead">{pick('See how four phishing-resistant methods work, then follow a sign-in through Entra and the two Azure web apps.','Vier phishingresistente Anmeldewege im Bild. Verfolge anschließend, wie Entra und die beiden Azure-Web-Apps eine Anmeldung verarbeiten.')}</p><div class="actions"><a class="cta" href="{package}">{pick('Download the image pack','Bildpaket herunterladen')} ↓</a><a class="link-light" href="#architecture">{arch} ↓</a></div></div><div class="hero-art"><img src="../architecture/azure-studio.webp" alt="{pick('Concept model of two workloads on one shared base.','Konzeptmodell zweier Anwendungen auf einer gemeinsamen Basis.')}" fetchpriority="high"></div></section>
<nav class="local" aria-label="{pick('On this page','Auf dieser Seite')}">{nav}</nav><section id="methods" class="section"><p class="kicker">01 / Microsoft Entra ID</p><h2>{images}</h2><p class="intro">{pick('Each sheet explains local verification, the credential and eligibility for the live pilot or the example restricted to approved hardware models.','Jede Tafel erklärt die lokale Freigabe, den Schlüssel und die Eignung für den Live-Piloten oder das Beispiel mit freigegebenen Hardwaremodellen.')}</p><div class="method-grid">"""
    compact='https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.3.0/authguidance-methods.zip'
    sheetitems=[(m['id'],m['title'][lang],m['caption'][lang],f'../method-cards/{m["id"]}-{lang}',880) for m in items[:4]]
    sheetitems.append(('overview',pick('Four sign-in methods','Vier Anmeldemethoden'),pick('Windows Hello for Business, macOS Platform SSO with Secure Enclave, a mobile Authenticator passkey and a FIDO2 security key.','Windows Hello for Business, macOS Platform SSO mit Secure Enclave, mobiler Authenticator-Passkey und FIDO2-Sicherheitsschlüssel.'),f'four-methods-{lang}',1024))
    for k,title,caption,asset,height in sheetitems:
        dst=folder/f'sheet-{k}-{lang}.html'
        other='en' if de else 'de'
        home='de.html' if de else 'index.html'
        dl=pick('Download image','Bild herunterladen')
        content=f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>{E(title)} · frank.cloud</title><link rel="icon" href="../mark.svg"><link rel="stylesheet" href="gallery.css"></head><body><header><div class="wrap mast"><div class="tagline"><a class="brand" href="../../index.html">frank<i>.</i>cloud</a><span>Authguidance</span></div><nav class="links"><a href="{home}#methods">{pick('Gallery','Galerie')}</a><a href="sheet-{k}-{other}.html" lang="{other}">{altlang}</a></nav></div></header><main class="wrap sheet-view"><p class="kicker">{images}</p><h1>{E(title)}</h1><p>{E(caption)}</p><figure><img src="{asset}.webp" width="1440" height="{height}" alt="{E(title+' · '+caption)}"></figure><p class="actions"><a href="{asset}.webp" download>{dl} (WebP) ↓</a><a href="{asset}.svg" download>SVG ↓</a><a href="{compact}">{pick('All four sheets','Alle vier Tafeln')} (ZIP) ↓</a></p></main></body></html>\n'''
        dst.write_text(content)
    jump=f'<p class="actions"><a href="{compact}">{pick("Download just these four methods","Nur diese vier Methoden herunterladen")} ↓</a><a href="sheet-overview-{lang}.html">{pick("Open the overview","Übersicht öffnen")} ↗</a><a href="four-methods-{lang}.svg" download>{pick("Overview SVG","Übersicht als SVG")} ↓</a></p>'
    html=html.replace('<div class="method-grid">',jump+'<div class="method-grid">')
    for i,m in enumerate(items[:4],1):
        k=m['id'];title=E(m['title'][lang]);art=f'../method-cards/{k}-{lang}';pic=f'../methods/{k}.webp'
        html+=f"""<article class="tile"><a href="sheet-{k}-{lang}.html" aria-label="{pick('Open method sheet','Methodentafel öffnen')} · {title}"><img width="1536" height="1024" src="{pic}" alt="{E(m['alt'][lang])}"></a><div class="copy"><span class="meta">PRA  /  0{i}</span><h3>{title}</h3><p>{E(m['caption'][lang])}</p><div class="actions"><a href="sheet-{k}-{lang}.html">{pick('Method sheet','Methodentafel')} ↗</a><a href="{art}.svg" download>SVG ↓</a><a href="{pic}" download>{pick('Photo','Foto')} ↓</a></div></div></article>"""
    html+=f'</div></section><section id="architecture" class="section"><p class="kicker">02 / Azure &amp; Entra</p><h2>{arch}</h2><p class="intro">{pick("Follow the sign-in and hosting paths. The diagram collection also shows the original build and both proposed edge designs.","Verfolge Anmeldung und Hosting. Die Diagrammsammlung zeigt auch den Original-Rebuild und beide Edge-Entwürfe.")}</p><div class="architecture-grid">'
    compare_label=pick('Compare Free F1, Medium Security and Best Security','Free F1, Medium Security und Best Security vergleichen')
    html=html.replace('<div class="architecture-grid">', f'<p class="actions"><a href="architecture-{lang}.html">{pick("All six diagrams with Microsoft product icons","Alle sechs Diagramme mit Microsoft-Produktsymbolen")} ↗</a><a href="hosting-{lang}.html">{compare_label} ↗</a></p><div class="architecture-grid">')
    for filename,title,caption in [('access',pick('The sign-in path','Weg der Anmeldung'),pick('App A reads your own registrations with delegated Graph access. App B tests the stronger policy. The plan rules run in report-only mode.','App A liest mit delegiertem Graph-Zugriff deine Registrierungen. App B prüft die stärkere Richtlinie. Die Plan-Regeln laufen im Berichtsmodus.')),('f1',pick('Hosting and federation','Hosting und Föderation'),pick('One Free F1 plan, two Linux sites and a separate managed identity trusted by each Entra app registration.','Ein Free-F1-Plan, zwei Linux-Sites und je eine verwaltete Identität mit einer Vertrauensbeziehung zur eigenen Entra-App-Registrierung.'))]:
        href=f'../blueprints/{filename}-{lang}.svg'
        preview=f'../blueprints/{filename}-{lang}.webp'
        html+=f'<article class="drawing"><a href="architecture-{lang}.html#{filename}" aria-label="{title}"><img width="1600" height="1000" loading="lazy" src="{preview}" alt="{caption}"></a><div class="copy"><h3>{title}</h3><p>{caption}</p><div class="actions"><a href="{preview}">{pick("Full size","Vollbild")} ↗</a><a href="{href}" download>SVG ↓</a></div></div></article>'
    html+=f'</div></section><section id="more" class="section"><p class="kicker">03 / {pick("Method inventory","Methodenbestand")}</p><h2>{more}</h2><p class="intro">{pick("These records do not establish a phishing-resistant credential. The illustrations describe the method families supported by the guide. Unrecognised records stay unclassified.","Diese Einträge belegen kein phishingresistentes Anmeldemittel. Die Motive zeigen die im Guide unterstützten Methodenfamilien. Unbekannte Registrierungen bleiben ungeklärt.")}</p><div class="other-grid">'
    for m in items[4:]:
        pic=f'../methods/{m["id"]}.webp';title=E(m['title'][lang]);group=pick('Setup or recovery','Einrichtung oder Wiederherstellung') if m['group']=='recovery' else pick('Other sign-in method','Weitere Anmeldemethode')
        html+=f'<article class="other"><img loading="lazy" width="77" height="77" src="{pic}" alt="{E(m["alt"][lang])}"><div class="copy"><small class="meta">{group}</small><h3>{title}</h3><p>{E(m["caption"][lang])}</p><a download href="{pic}">{pick("Download photo","Foto herunterladen")} ↓</a></div></article>'
    note=pick('AI-generated illustrative images. Device shapes and screens are examples. No personal sign-in data is shown.','KI-generierte Symbolbilder. Geräte und Anzeigen sind exemplarisch. Es werden keine persönlichen Anmeldedaten gezeigt.')
    html+=f'</div><p class="fine">{note}</p></section></main><footer><div class="wrap foot"><span>frank.cloud  /  Authguidance</span><div class="links"><a href="{package}">ZIP ↓</a><a href="https://github.com/FiraSenax/frank-auth-guidance/blob/main/docs/visuals/README.md">{pick("Image credits and sources","Bildnachweise und Quellen")}</a></div></div></footer></body></html>\n'
    editions = [
        ('touch.webp',pick('Original USB edition','Original vom USB-Stick'),pick('First editorial key photograph.','Erstes redaktionelles Schlüsselmotiv.')),
        ('key-study.webp',pick('Glass studio series','Studio mit Glas'),pick('Hardware study on illuminated glass.','Hardwarestudie auf beleuchtetem Glas.')),
        ('prism-key.webp',pick('Prism series','Prisma-Serie'),pick('Security key and coloured light trails.','Sicherheitsschlüssel mit farbigen Lichtspuren.')),
        ('methods/key.webp',pick('Method photography','Methodenfotografie'),pick('One photograph for each method family.','Ein Foto je Methodenfamilie.')),
        ('rollout/cover.webp',pick('Rollout rehearsal','Rollout-Probe'),pick('A laptop, phone and key on a graphite desk.','Laptop, Telefon und Schlüssel auf einem dunklen Tisch.')),
        ('rollout/workplace.webp',pick('Workplace cover','Titelmotiv am Arbeitsplatz'),pick('The same decision at an employee’s desk.','Die Anmeldung aus Sicht einer Mitarbeiterin.'))
    ]
    edition_html=f'<section class="section" id="editions"><h2>{pick("Image editions","Bildserien")}</h2><p class="intro">{pick("Use these editions of the frank.cloud artwork for your own guide. The rollout pack includes all seven new original illustrations.","Diese Versionen der frank.cloud-Motive kannst du für deinen eigenen Guide verwenden. Das Rollout-Paket enthält alle sieben neuen Originalbilder.")}</p><div class="edition-grid">'
    for asset,title,desc in editions:
        edition_html+=f'<figure><img src="../{asset}" width="1536" height="1024" loading="lazy" alt="{E(desc)}"><figcaption><strong>{E(title)}</strong> · <a href="../{asset}" download>WebP ↓</a></figcaption></figure>'
    edition_html+='</div><p><a href="https://github.com/FiraSenax/frank-auth-guidance/releases/download/v1.3.0/authguidance-rollout-images.zip">'+pick('Download the seven rollout illustrations','Sieben Rollout-Motive herunterladen')+' ↓</a></p></section>'
    html=html.replace('</main>',edition_html+'</main>').replace('</nav><section id="methods"',f'<a href="#editions">{pick("Image editions","Bildserien")}</a></nav><section id="methods"')
    (folder/('de.html' if de else 'index.html')).write_text(html)
