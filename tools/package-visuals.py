"""Pack portable image releases without credentials, private graph data or live app settings."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from struct import unpack
from zipfile import ZipFile,ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]
arg=argparse.ArgumentParser()
for name in ('originals','renders','app_zip','output'):arg.add_argument(name,type=Path)
arg.add_argument('--rollout-originals',type=Path,help='Directory containing the seven rollout PNG originals (or originals/rollout in a full pack).')
ns=arg.parse_args();ns.output.mkdir(parents=True,exist_ok=True)
catalog=json.loads((root/'assets/visuals/catalog.json').read_text())
main=[row['id'] for row in catalog[:4]]
allphotos=[row['id'] for row in catalog]+['azure-studio']
assert len(main)==4 and len(allphotos)==12
destinations={}
def add(name,value):
    if name in destinations:raise ValueError('Duplicate '+name)
    destinations[name]=value.read_bytes() if isinstance(value,Path) else value
def png(source):
    data=source.read_bytes()
    if data[:8]!=b'\x89PNG\r\n\x1a\n' or min(unpack('>II',data[16:24]))<850:raise ValueError('Invalid or small PNG '+source.name)
    return data
def write(name):
    entries=dict(destinations)
    sums=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in sorted(entries.items()))
    entries['SHA256SUMS.txt']=sums.encode()
    with ZipFile(ns.output/name,'w',ZIP_DEFLATED,compresslevel=5) as z:
        for k,v in sorted(entries.items()):z.writestr(k,v)
    with ZipFile(ns.output/name) as z:
        if z.testzip() is not None:raise ValueError('Corrupt archive')
    print(name,len(entries),'files')
def meta(compact):
    add('LICENSE',root/'LICENSE')
    subset=[row for row in catalog if not compact or row['id'] in main]
    add('catalog.json',(json.dumps(subset,ensure_ascii=False,indent=2)+'\n').encode())
    raw=(root/'docs/visuals/PROMPTS.md').read_text().split('\n## ')
    if compact:
        raw=[raw[0],*(entry for entry in raw[1:] if entry.split('\n',1)[0] in main)]
    prompt='\n## '.join(raw)
    prompt=prompt.replace('../../assets/methods/','photos/' if compact else 'guide/assets/methods/').replace('../../assets/architecture/','guide/assets/architecture/')
    add('PROMPTS.md',prompt.encode())
meta(True)
for k in main:
    add('photos/'+k+'.png',png(ns.originals/(k+'.png')))
    add('photos/'+k+'.webp',root/'assets/methods'/(k+'.webp'))
    for lang in ('de','en'):
        base=k+'-'+lang
        add('method-cards/'+base+'.svg',root/'assets/method-cards'/(base+'.svg'))
        add('method-cards/'+base+'.png',png(ns.renders/'method-cards'/(base+'.png')))
for lang in ('de','en'):
    base='four-methods-'+lang
    add('overview/'+base+'.svg',root/'assets/visuals'/(base+'.svg'))
    add('overview/'+base+'.png',png(ns.renders/'overview'/(base+'.png')))
add('README.txt',('Vier Anmeldemethoden / Four sign-in methods\n\nphotos/ contains the original PNG illustrations and optimized WebP files.\nmethod-cards/ contains each full-size DE/EN sheet as an editable self-contained SVG and a large PNG.\noverview/ contains both group sheets. For Windows Hello for Business, macOS Platform SSO with Secure Enclave, a mobile Authenticator passkey and a FIDO2 security key.\n\nAlle Fotos sind KI-generierte Symbolbilder. Die Screens sind fiktiv. Die Tafel zum Hardwareprofil beschreibt ein Beispiel. Die integrierte phishingresistente MFA-Stärke gilt im Live-Piloten.\n\nKeep the MIT license when reusing the files.\n').encode())
write('authguidance-methods.zip')
destinations.clear();meta(False)
for k in allphotos:add('originals/'+k+'.png',png(ns.originals/(k+'.png')))
for folder,stems in [('method-cards',main),('architecture',['azure','access','hosting-f1','hosting-medium','hosting-best','hosting-options']),('overview',['four-methods'])]:
    for k in stems:
        for lang in ('de','en'):
            name=k+'-'+lang+'.png';add('png/'+folder+'/'+name,png(ns.renders/folder/name))
rollout = ns.rollout_originals or ns.originals/'rollout'
rollout_names = ['cover','workplace','windows','mac','phone','rehearsal','sync']
for name in rollout_names:
    add('originals/rollout/'+name+'.png',png(rollout/(name+'.png')))
add('ROLLOUT-PROMPTS.md',(root/'docs/visuals/ROLLOUT-PROMPTS.md').read_text().replace('../../assets/rollout/','guide/assets/rollout/').encode())
with ZipFile(ns.app_zip) as app:
    for name in app.namelist():
        if name.startswith('public/') and not name.endswith('/'):
            rel=Path(name.removeprefix('public/'))
            if rel.is_absolute() or '..' in rel.parts:raise ValueError(name)
            content=app.read(name)
            if content!=(root/rel).read_bytes():raise ValueError('App ZIP differs from source '+str(rel))
            add('guide/'+rel.as_posix(),content)
blueprints = sorted((root/'assets/blueprints').glob('*.svg'))
assert len(blueprints)==12
for blueprint in blueprints:
    add('png/blueprints/'+blueprint.stem+'.png',png(ns.renders/'blueprints'/(blueprint.stem+'.png')))
add('MICROSOFT-ICONS.md',root/'tools/architecture-icons/NOTICE.md')
add('README.txt',('Authguidance · Bildpaket / image pack\n\nDeutsch: guide/assets/visuals/de.html\nEnglish: guide/assets/visuals/index.html\n\nOpen either gallery in a browser. Images and charts work offline. Links to the live pilot, Microsoft, GitHub and online documentation need internet access.\n\npng/blueprints/    High-resolution Azure and Entra diagrams with Microsoft product icons.\noriginals/    Original PNGs of eleven method illustrations and the two-app hosting illustration. originals/rollout/ contains the seven rollout photographs.\npng/          Large DE/EN exports of the four method sheets, the overview and all architecture diagrams.\nguide/assets/architecture/    Self-contained SVG architecture diagrams.\nguide/assets/method-cards/     Four method sheets in both languages as self-contained SVG.\nguide/assets/methods/          Optimized WebP photographs.\nguide/assets/visuals/          Galleries, overview sheets and bilingual catalog.\n\nAlle Fotos sind KI-generierte Symbolbilder. Geräte und Anzeigen sind exemplarisch. F1 und Entra zeigen den laufenden Piloten. Medium und Best sind Entwürfe.\n\nSee MICROSOFT-ICONS.md for Microsoft service symbols. Keep LICENSE when sharing the project assets. The Manrope font in guide/assets/fonts has its own OFL license. Product names belong to their owners. See PROMPTS.md for image credits.\n').encode())
write('authguidance-visuals.zip')

destinations.clear()
add('LICENSE',root/'LICENSE')
add('PROMPTS.md',(root/'docs/visuals/ROLLOUT-PROMPTS.md').read_text().replace('../../assets/rollout/','webp/').encode())
for name in rollout_names:
    add('originals/'+name+'.png',png(rollout/(name+'.png')))
    add('webp/'+name+'.webp',root/'assets/rollout'/(name+'.webp'))
write('authguidance-rollout-images.zip')

destinations.clear()
add('LICENSE',root/'LICENSE')
add('MICROSOFT-ICONS.md',root/'tools/architecture-icons/NOTICE.md')
add('README.txt',('Authguidance architecture diagrams in English and German\n\n'
    'rebuild shows the sanitized source reconstruction. access and f1 show the frank.cloud pilot. '
    'medium and best illustrate proposed deployments. compare places the three hosting choices side by side.\n'
    'svg/ contains portable editable vectors. png/ contains 3200 x 2000 exports. webp/ contains web previews.\n'
    'Microsoft retains the rights to its icons. See MICROSOFT-ICONS.md for sources and terms.\n').encode())
for blueprint in blueprints:
    add('svg/'+blueprint.name,blueprint)
    add('png/'+blueprint.stem+'.png',png(ns.renders/'blueprints'/(blueprint.stem+'.png')))
    add('webp/'+blueprint.stem+'.webp',blueprint.with_suffix('.webp'))
write('authguidance-architecture.zip')
