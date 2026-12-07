"""Rebuild the two self-contained pilot diagrams using the standard library."""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'assets' / 'architecture'
W,H = 1600,1000
navy='#111e37'; ink='#132441'; muted='#495d75'; pale='#dae4ed'
blue='#1c55cd'; teal='#006953'; violet='#683eb8'; white='#ffffff'; orange='#9a4810'

def t(x,y,txt,size=21,fill=ink,weight=500,extra=''):
    return f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" fill="{fill}" font-weight="{weight}" {extra}>{escape(txt)}</text>'
def tag(x,y,txt,col=muted):
    return t(x,y,txt,15,col,700,'letter-spacing="1.7"')
def multi(x,y,lines,sz=20,fill=muted,dy=28,wt=500):
    return ''.join(t(x,y+i*dy,text,sz,fill,wt) for i,text in enumerate(lines))
def box(x,y,w,h,fill,stroke='none',r=20,attr=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" {attr}/>'
def path(coords,col,width=3,more=''):
    return f'<path d="{coords}" fill="none" stroke="{col}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {more}/>'
def line(x,y,x2,y2,col,width=3,more=''):
    return path(f'M{x} {y} L{x2} {y2}',col,width,more)
def arrow(x1,y1,x2,y2,col):
    return line(x1,y1,x2,y2,col,3)+path(f'M{x2-8} {y2-6} L{x2} {y2} L{x2-8} {y2+6}',col,3)
def circle(x,y,r,fill,stroke='none'):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}"/>'
def dot(x,y,col):
    return circle(x,y,6,white,col)+circle(x,y,2.4,col)
def glyph(kind,x,y,col,scale=1):
    shapes={
        'web':'<rect x="3" y="5" width="32" height="24" rx="4"/><path d="M3 13h32 M12 35h15 M20 29v6 M8 9h1 M12 9h1"/>',
        'person':'<circle cx="19" cy="12" r="6"/><path d="M6 32c1-8 7-11 13-11s12 3 13 11"/>',
        'policy':'<path d="M6 6h27v26H6z M12 13h14 M12 20h8 M12 26h6"/><path d="m23 24 4 4 8-10"/>',
        'app':'<rect x="3" y="5" width="32" height="27" rx="4"/><path d="M3 13h32 M8 9h1 M12 9h1 M14 19l-4 4 4 4 M24 19l4 4-4 4"/>',
        'graph':'<path d="m10 11 19 7-15 13-4-20 M10 11l13-6 6 13"/><circle cx="10" cy="11" r="3" fill="currentColor"/><circle cx="29" cy="18" r="3" fill="currentColor"/><circle cx="14" cy="31" r="3" fill="currentColor"/><circle cx="23" cy="5" r="3" fill="currentColor"/>',
        'result':'<rect x="6" y="3" width="25" height="32" rx="4"/><path d="m12 16 4 4 8-9 M12 26h13"/>',
        'log':'<path d="M9 3h16l6 7v24H9z M24 3v9h7 M14 18h11 M14 24h11 M14 29h7"/>',
        'id':'<rect x="2" y="7" width="34" height="24" rx="4"/><circle cx="13" cy="17" r="3.5"/><path d="M7 25c1-5 10-5 12 0 M22 15h8 M22 21h6"/>',
        'cloud':'<path d="M10 29a8 8 0 0 1-1-16 11 11 0 0 1 21-1 8.5 8.5 0 0 1 0 17z"/>',
        'layers':'<path d="m2 12 17-8 17 8-17 8z M3 20l16 8 16-8 M3 28l16 8 16-8"/>',
        'key':'<circle cx="12" cy="16" r="7"/><path d="M19 16h16v6h-5v-3h-5"/>',
    }
    return f'<g transform="translate({x} {y}) scale({scale})" color="{col}" fill="none" stroke="{col}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">{shapes[kind]}</g>'
def mark(x,y,s,col):
    return circle(x,y,20,col)+t(x,y+7,s,22,white,700,'text-anchor="middle"')
def prism(x,y,s,skin,side,top):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="m0 0 50-25 50 25-50 26z" fill="{top}"/><path d="m0 0 50 26v14L0 14z" fill="{skin}"/><path d="m50 26 50-26v14L50 40z" fill="{side}"/></g>'
def header(n,section,title,sub,azure=False):
    a=box(0,0,W,H,'#edf2f6',r=0)+box(0,0,W,222,'url(#header)',r=0)
    a+=box(986,0,614,222,'url(#grid)',r=0)+line(60,63,101,63,'#7eefcb',5)
    a+=tag(118,69,'FRANK.CLOUD   /   AUTHGUIDANCE','#d7e9f4')
    a+=t(60,144,title,54,white,700,'letter-spacing="-2"')+t(62,190,sub,23,'#d0e0ec',400)
    a+=prism(1320,125,1.05,'#2246aa','#1c397f','#7198ed')+prism(1320,102,1.05,'#2464bc','#213d8c','#9dc6ff')
    if azure:
        a+=prism(1320,78,1.05,'#137f90','#28649f','#91e9de')
    else:
        a+=prism(1360,73,.8,'#6855bc','#5140a0','#b7abfb')
    a+=t(1537,58,'0'+str(n)+' / 02',17,'#cee5f6',700,'text-anchor="end" letter-spacing="2"')
    return a
def footer():
    return line(60,951,1540,951,'#b4c6d6',1)+tag(60,978,'FRANK.CLOUD   /   '+('PILOT ARCHITECTURE'))+t(1540,978,'07 DEC 2026   •   F1 / WEST EUROPE',14,muted,700,'text-anchor="end" letter-spacing="1.5"')
def sign():
    s=header(1,'entra','Two apps. Two sign-ins.','How the pilot separates the method inventory from the access decision.')
    for x,label in [(60,'01   USER'),(337,'02   MICROSOFT ENTRA ID'),(781,'03   AZURE APP SERVICE'),(1195,'04   RESULT')]:
        s+=tag(x,274,label)
    # The fork is the human opening A or B. There is no token exchange from A to B.
    s+=path('M247 522 H278 M278 416 V635','#6b7b92',3)
    s+=arrow(278,416,330,416,blue)+arrow(278,635,330,635,violet)+dot(278,522,muted)
    s+=box(60,439,187,172,navy)+glyph('web',84,461,'#9bdbff',1.18)+t(83,547,'Browser',30,white,700)+multi(83,579,['Pilot account'],20,'#d2e1f3')
    for i,(y,letter,col,tint,req,title,result,ico) in enumerate([
        (317,'A',blue,'#e6efff','MFA','Method guide','Microsoft Graph','graph'),
        (536,'B',violet,'#f1ecff','Phishing-resistant MFA','Access test','Sign-in result','result')]):
        s+=box(337,y,350,193,white,'#c7d4e4')+mark(370,y+39,letter,col)+tag(401,y+45,'POLICY'+' '+letter,col)
        s+=t(361,y+99,req,27,ink,700,'letter-spacing="-.7"')
        s+=multi(361,y+139,['Target · app '+letter,'State · enabled'],19,muted,28)
        s+=arrow(690,y+99,774,y+99,col)
        s+=box(781,y,315,193,tint)+glyph('app',804,y+22,col)+tag(854,y+47,'WEB-APP '+letter,col)
        s+=t(805,y+99,title,32,ink,700,'letter-spacing="-1"')
        s+=multi(805,y+139,['Own token audience','and local session'],19,muted,28)
        s+=arrow(1099,y+99,1188,y+99,teal if i==0 else violet)
        s+=box(1195,y,345,193,white,'#c7d4e4')+glyph(ico,1218,y+20,teal if i==0 else violet)+t(1219,y+99,result,29,ink,700,'letter-spacing="-.7"')
        rr=(['Own registrations', 'UserAuthenticationMethod.Read'] if i==0 else ['No method inventory','SSO can satisfy the policy.'])
        s+=multi(1219,y+138,rr,18,muted,28)
    s+=box(60,775,1480,136,navy)+box(85,799,5,84,'#eabc78',r=2)
    s+=tag(113,822,'COMPARISON IN ENTRA','#f7d8a8')+t(112,866,'Conditional Access Policy Plan',32,white,700,'letter-spacing="-1"')
    s+=line(679,803,679,881,'#445672',1)
    s+=multi(716,835,['Two report-only rules mirror the app targets and strengths.','The active policies enforce access. Check the applied policy in the sign-in log.'],20,'#d8e6f4',33)
    return s+footer()
def azure():
    s=header(2,'azure','One plan. Two web apps.','Azure hosts both sites. Each uses its own identity and Entra registration.',True)
    # The nested boundaries distinguish hosting resources, identities and the separate Entra tenant.
    s+=box(60,263,873,499,'#e1edf6','#bbcfdf')+glyph('cloud',85,288,blue)
    s+=tag(137,306,'MICROSOFT AZURE',blue)+t(87,352,'Pilot resource group',33,ink,700,'letter-spacing="-1"')
    s+=t(89,381,'West Europe',18,muted,500)
    s+=box(86,411,474,319,white,'#b7d1e5')+glyph('layers',107,427,blue,.83)
    s+=tag(150,449,'APP SERVICE PLAN',blue)+t(111,486,'Free F1  /  Linux',28,ink,700)
    for y,k,col,tint,hname in [(509,'A',blue,'#ebf3ff','frank-authguidance'),(623,'B',violet,'#f2edfc','frank-authguidance-proof')]:
        s+=box(111,y,423,85,tint,r=12)+mark(141,y+41,k,col)+t(173,y+37,hname,22,ink,700,'letter-spacing="-.4"')+t(173,y+64,'Web App   ·   .NET 10',18,muted)
    s+=tag(610,452,'HOST IDENTITIES',teal)
    s+=t(610,483,'User-assigned',21,muted,500)
    for y,letter,col in [(509,'A',blue),(623,'B',violet)]:
        s+=arrow(536,y+43,600,y+43,col)+box(607,y,299,85,white,'#c1d6dc',r=12)
        s+=glyph('id',623,y+23,col,.9)+t(673,y+37,'Managed Identity',21,ink,700)+t(673,y+64,'Host '+letter,18,muted)
    s+=box(1031,263,509,499,'#eae6f8','#cfc3e6')+glyph('policy',1055,288,violet)
    s+=tag(1107,306,'MICROSOFT ENTRA ID',violet)+t(1058,352,'Tenant frank.cloud',33,ink,700,'letter-spacing="-1"')
    s+=t(1059,381,'Two single-tenant applications',18,muted)
    s+=tag(1059,452,'APP REGISTRATIONS',violet)
    s+=t(1059,483,'One audience per app',21,muted)
    for y,letter,col,role in [(509,'A',blue,'Method guide'),(623,'B',violet,'Access test')]:
        s+=arrow(907,y+43,1053,y+43,col)
        s+=box(1060,y,451,85,white,'#cbc2da',r=12)+mark(1091,y+41,letter,col)
        s+=t(1124,y+38,role,23,ink,700)+t(1124,y+65,'Federated credential',17,muted)
    s+=box(60,800,1480,111,navy)
    s+=glyph('key',88,835,'#97e4ce')+tag(144,838,'TRUST','#a9eed9')
    s+=t(145,875,'One identity per registration',29,white,700,'letter-spacing="-.6"')
    s+=line(682,825,682,887,'#445672',1)
    s+=multi(718,846,['The app uses its managed identity as a federated client credential.','Both sites use HTTPS on their own azurewebsites.net hostnames.'],20,'#d8e6f4',28)
    return s+footer()

def document(id,title,desc,drawing):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="{id}-title {id}-desc" xml:lang="en">
<title id="{id}-title">{escape(title)}</title><desc id="{id}-desc">{escape(desc)}</desc>
<defs><linearGradient id="header" x2="1" y2="0" gradientUnits="objectBoundingBox"><stop stop-color="#102039"/><stop offset=".55" stop-color="#1b3156"/><stop offset="1" stop-color="#193d62"/></linearGradient><pattern id="grid" width="34" height="34" patternUnits="userSpaceOnUse"><path d="M0 0h34 M0 0v34" fill="none" stroke="#92bbd7" opacity=".14" stroke-width="1"/></pattern></defs>
{drawing}</svg>\n'''
def main():
    OUT.mkdir(exist_ok=True,parents=True)
    for name,fn,title,desc in [
        ('access',sign,'Two apps, two sign-ins',
         'App A requires MFA and reads the signed-in user’s methods through delegated Graph access. App B requires phishing-resistant MFA and has no inventory access. Two plan rules run in report-only mode.'),
        ('azure',azure,'One plan for two web apps',
         'One Linux Free F1 plan in West Europe hosts two websites. Each has a separate user-assigned managed identity trusted by its own Entra app registration.')]:
        (OUT/f'{name}-en.svg').write_text(document(name,title,desc,fn()))
if __name__=='__main__':main()
