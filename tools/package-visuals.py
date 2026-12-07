"""Pack portable image releases without credentials, private graph data or live app settings."""
import argparse,hashlib,json,zipfile
from pathlib import Path
from struct import unpack
from zipfile import ZipFile,ZIP_DEFLATED
root=Path(__file__).resolve().parents[1]
arg=argparse.ArgumentParser()
for name in ('originals','renders','static_zip','output'):arg.add_argument(name,type=Path)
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
    base=k+'-en'
    add('method-cards/'+base+'.svg',root/'assets/method-cards'/(base+'.svg'))
    add('method-cards/'+base+'.png',png(ns.renders/'method-cards'/(base+'.png')))
base='four-methods-en'
add('overview/'+base+'.svg',root/'assets/visuals'/(base+'.svg'))
add('overview/'+base+'.png',png(ns.renders/'overview'/(base+'.png')))
add('README.txt', b'Four sign-in methods\n\nphotos/ contains original PNG illustrations and optimized WebP files. method-cards/ contains four English method sheets as editable SVGs and large PNGs. overview/ contains the group sheet. The images use fictional devices and screens. Keep LICENSE when sharing the project assets.\n')
write('authguidance-methods.zip')
destinations.clear();meta(False)
for k in allphotos:add('originals/'+k+'.png',png(ns.originals/(k+'.png')))
for folder,stems in [('method-cards',main),('architecture',['azure','access','hosting-f1','hosting-medium','hosting-best','hosting-options']),('overview',['four-methods'])]:
    for k in stems:
        name=k+'-en.png'
        add('png/'+folder+'/'+name,png(ns.renders/folder/name))
rollout = ns.rollout_originals or ns.originals/'rollout'
rollout_names = ['cover','workplace','windows','mac','phone','rehearsal','sync']
for name in rollout_names:
    add('originals/rollout/'+name+'.png',png(rollout/(name+'.png')))
add('ROLLOUT-PROMPTS.md',(root/'docs/visuals/ROLLOUT-PROMPTS.md').read_text().replace('../../assets/rollout/','guide/assets/rollout/').encode())
with ZipFile(ns.static_zip) as site:
    for entry in site.infolist():
        if entry.is_dir():
            continue
        rel=Path(entry.filename)
        if rel.is_absolute() or '..' in rel.parts:
            raise ValueError(f'Unexpected static path: {rel}')
        content=site.read(entry)
        if rel.parent==Path('.') and rel.suffix=='.html':
            if b'data-static-demo' not in content:
                raise ValueError(f'Expected a static preview: {rel}')
        elif content!=(root/rel).read_bytes():
            raise ValueError(f'Static ZIP differs from source: {rel}')
        add('guide/'+rel.as_posix(),content)
blueprints = sorted((root/'assets/blueprints').glob('*-en.svg'))
assert len(blueprints)==6
for blueprint in blueprints:
    add('png/blueprints/'+blueprint.stem+'.png',png(ns.renders/'blueprints'/(blueprint.stem+'.png')))
add('MICROSOFT-ICONS.md',root/'tools/architecture-icons/NOTICE.md')
add('README.txt', b'Authguidance image pack\n\nOpen guide/assets/visuals/index.html in a browser. Images and charts work offline. The included guide uses sample accounts. External documentation requires internet access.\n\noriginals/ contains the original method, hosting and rollout illustrations. png/ contains large English method sheets and architecture diagrams. guide/ contains the static website, editable SVGs and optimized WebP files. The seven rollout images are under originals/rollout/.\n\nThe images are illustrative. F1 shows the build-kit template. Medium and Best are reference designs. See MICROSOFT-ICONS.md for Microsoft service symbols, LICENSE for project assets, the OFL in guide/assets/fonts for Manrope and PROMPTS.md for image credits.\n')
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
add('README.txt',('Authguidance architecture diagrams\n\n'
    'rebuild shows the sanitized source reconstruction. access and f1 show the two-app template. '
    'medium and best illustrate proposed deployments. compare places the three hosting choices side by side.\n'
    'svg/ contains portable editable vectors. png/ contains 3200 x 2000 exports. webp/ contains web previews.\n'
    'Microsoft retains the rights to its icons. See MICROSOFT-ICONS.md for sources and terms.\n').encode())
for blueprint in blueprints:
    add('svg/'+blueprint.name,blueprint)
    add('png/'+blueprint.stem+'.png',png(ns.renders/'blueprints'/(blueprint.stem+'.png')))
    add('webp/'+blueprint.stem+'.webp',blueprint.with_suffix('.webp'))
write('authguidance-architecture.zip')
