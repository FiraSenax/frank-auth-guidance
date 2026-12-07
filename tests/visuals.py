"""Public asset integrity, image mappings, SVG accessibility, reproducibility and ZIP contents."""
from pathlib import Path
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
import hashlib, json, zipfile, subprocess, sys
root=Path(__file__).resolve().parents[1]
cat=json.loads((root/'assets/visuals/catalog.json').read_text())
assert len(cat)==len({m['id'] for m in cat})==len({m['record'] for m in cat})==11
assert [m['id'] for m in cat if m['group']=='pra']==['windows','mac','phone','key']
for m in cat:
    img=root/'assets/methods'/(m['id']+'.webp')
    assert img.read_bytes()[8:12]==b'WEBP' and set(m['alt'])=={'en'} and m['alt']['en']
def generated():
    return sorted([*root.glob('assets/architecture/*.svg'),*root.glob('assets/blueprints/*.svg'),*root.glob('assets/method-cards/*.svg'),*root.glob('assets/visuals/*.svg'),*root.glob('assets/visuals/*.html')])
def hashes():return {f:hashlib.sha256(f.read_bytes()).digest() for f in generated()}
before=hashes()
for script in ('draw-architecture','draw-cloud-architecture','draw-method-cards','draw-method-index','draw-hosting-options','build-visual-gallery'):
    subprocess.run([sys.executable,str(root/'tools'/(script+'.py'))],check=True)
assert hashes()==before
svgs=[f for f in generated() if f.suffix=='.svg']
assert len(svgs)==17
for file in svgs:
    view=ET.parse(file).getroot()
    assert view.get('role')=='img' and view.find('{*}title').text and view.find('{*}desc').text
    for image in view.findall('.//{*}image'):
        assert image.get('{http://www.w3.org/1999/xlink}href','').startswith('data:image/webp;base64,')
class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        item=dict(attrs)
        for key in ('href','src'):
            v=item.get(key,'')
            if not v or v.startswith(('https://','#')):continue
            f=(self.source.parent/v.split('?')[0].split('#')[0]).resolve()
            assert f.is_relative_to(root) and f.is_file(),(self.source,v)
        href=item.get('href','')
        if href.endswith('.svg') and ('method-cards/' in href or 'four-methods-' in href):
            assert 'download' in item,(self.source,href)
            preview=(self.source.parent/href).with_suffix('.webp')
            assert preview.read_bytes()[8:12]==b'WEBP',preview
        if tag=='img':assert item.get('alt')
for f in root.glob('assets/visuals/*.html'):
    parser=Links();parser.source=f;parser.feed(f.read_text())
atlas=(root/f'assets/visuals/architecture-en.html').read_text()
for name in ('access','f1','medium','best','rebuild','compare'):
    assert f'id="{name}"' in atlas and f'{name}-en.webp' in atlas
    image=ET.parse(root/f'assets/blueprints/{name}-en.svg').getroot()
    ids=[e.attrib['id'] for e in image.iter() if 'id' in e.attrib]
    assert len(set(ids))==len(ids)
    used=image.findall('.//{*}use')
    assert used and all(e.attrib['href'][1:] in ids for e in used)
for card in ('windows','mac','phone','key','overview'):
    sheet=(root/f'assets/visuals/sheet-{card}-en.html').read_text()
    assert 'name="viewport"' in sheet and '.webp" width="1440"' in sheet
text=(root/f'assets/visuals/hosting-en.html').read_text()
for part in ('f1','medium','best'):
    assert f'id="{part}"' in text and f'../blueprints/{part}-en.svg' in text
for term in ('X-Azure-FDID','AzureFrontDoor.Backend','Private Link','P1v3','UserAuthenticationMethod.Read','SCM'):
    assert term in text
if len(sys.argv)>1:
    with zipfile.ZipFile(sys.argv[1]) as z:
        for directory in ('visuals','architecture','method-cards','methods','rollout','blueprints'):
            for f in (root/'assets'/directory).glob('*'):
                assert z.read('public/'+f.relative_to(root).as_posix())==f.read_bytes(),f
if len(sys.argv)>2:
    with zipfile.ZipFile(sys.argv[1]) as app, zipfile.ZipFile(sys.argv[2]) as site:
        public={name.removeprefix('public/') for name in app.namelist() if name.startswith('public/') and not name.endswith('/')}
        assert {file.filename for file in site.infolist() if not file.is_dir()}==public
        pages=set(path.name for path in root.glob('*.html'))
        for name in public:
            data=site.read(name)
            if name in pages:
                assert b'<html lang="en" data-static-demo>' in data, name
            else:
                assert data==app.read('public/'+name),name
        home = site.read('index.html')
        assert b'id="inventory-link" href="checker.html"' in home
        assert b'id="test-link" href="compare.html#app-policies"' in home
        assert b'.azurewebsites.net' not in home
        assert b'id="app-policies"' in site.read('compare.html')
        evidence=json.loads(site.read('assets/readiness-profiles.json'))
        for profile in evidence['profiles']:
            assert len(profile['checks'])==len(set(profile['checks']))
            assert set(profile['checks'])<=set(evidence['checks'])
print('Verified all art, the English gallery, generated diagrams and selection of the four PRA methods.')
