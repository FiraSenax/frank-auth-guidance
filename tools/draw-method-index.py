"""Render a reusable photographic index of the four supplied PRA guides."""
from pathlib import Path
from base64 import b64encode
from html import escape
import json
root=Path(__file__).resolve().parents[1]
cat=json.loads((root/'assets/visuals/catalog.json').read_text())
for lang in ('de','en'):
    de=lang=='de'
    title='Vier Wege zur phishingresistenten Anmeldung' if de else 'Four ways to a phishing-resistant sign-in'
    s=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-labelledby="t d" xml:lang="{lang}" width="1440" height="1024" viewBox="0 0 1440 1024"><title id="t">{title}</title><desc id="d">{escape(". ".join(x["alt"][lang] for x in cat[:4]))}</desc><rect width="1440" height="1024" fill="#12243b"/>'
    def txt(x,y,text,size,weight,color,extra=''):
        return f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" {extra}>{escape(text)}</text>'
    s+='<rect x="44" y="35" width="38" height="4" fill="#a5efda"/>'
    s+=txt(99,43,'FRANK.CLOUD   /   AUTHGUIDANCE',17,700,'#d7e8f4','letter-spacing="1.7"')+txt(44,110,title,48,700,'#fff','letter-spacing="-1.7"')
    for i,m in enumerate(cat[:4]):
        x=44+(i%2)*687;y=150+(i//2)*418
        data=b64encode((root/'assets/methods'/f'{m["id"]}.webp').read_bytes()).decode()
        s+=f'<defs><clipPath id="frame{i}"><rect x="{x}" y="{y}" width="664" height="392" rx="14"/></clipPath></defs><g clip-path="url(#frame{i})"><rect x="{x}" y="{y}" width="664" height="392" fill="#f3f6f7"/><image x="{x}" y="{y}" width="664" height="316" preserveAspectRatio="xMidYMid slice" xlink:href="data:image/webp;base64,{data}"/></g>'
        s+=txt(x+20,y+366,f'0{i+1}',22,700,'#006c59')+txt(x+68,y+368,m['title'][lang],31,700,'#13233a','letter-spacing="-.6"')
    s+=txt(44,1002,'KI-generierte Symbolbilder' if de else 'AI-generated illustrative images',17,500,'#c4d6e5')+'</svg>\n'
    (root/f'assets/visuals/four-methods-{lang}.svg').write_text(s)
