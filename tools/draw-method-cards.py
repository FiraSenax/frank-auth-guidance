"""Generate printable DE/EN method cards. Each SVG embeds one original WebP."""
import base64
from pathlib import Path
from html import escape as E

root=Path(__file__).resolve().parents[1]
out=root/'assets'/'method-cards'
# title lines, unlock instruction, credential operation, hardware-only outcome
DATA={
 'windows':{
 'de':[['Windows Hello','for Business'],['PIN, Gesicht oder Fingerabdruck','geben den Schlüssel lokal frei.'],['Der private Schlüssel bleibt an das','registrierte Windows-Gerät gebunden.'],['Außerhalb des Modellprofils.']],
 'en':[['Windows Hello','for Business'],['A PIN, face or fingerprint unlocks','the credential on the device.'],['The private key is bound to the','registered Windows device.'],['Outside the model restriction.']]},
 'mac':{
 'de':[['Platform SSO','auf dem Mac'],['Der Benutzer entsperrt den Mac.','Touch ID ist eine lokale Option.'],['Im Secure-Enclave-Profil schützt','der Mac den privaten Schlüssel.'],['Außerhalb des Modellprofils.']],
 'en':[['Platform SSO','on macOS'],['The user unlocks their Mac.','Touch ID is one local option.'],['With the Secure Enclave profile,','the Mac protects the private key.'],['Outside the model restriction.']]},
 'phone':{
 'de':[['Mobiler Passkey','in Authenticator'],['Passkey auswählen und am Telefon','mit Biometrie oder PIN freigeben.'],['Der Passkey signiert eine Anfrage','für den zugehörigen Dienst.'],['Außerhalb des Modellprofils.']],
 'en':[['Mobile passkey','in Authenticator'],['Choose the passkey and unlock it','on the phone with biometrics or PIN.'],['The passkey signs a challenge','bound to the relying party.'],['Outside the model restriction.']]},
 'key':{
 'de':[['FIDO2-','Sicherheitsschlüssel'],['Schlüssel verbinden oder per NFC','antippen und die Abfrage bestätigen.'],['Der Schlüssel signiert die Anfrage.','PIN oder Biometrie kann nötig sein.'],['Gelistetes Modell und attestierte','Registrierung im Checker prüfen.']],
 'en':[['FIDO2','security key'],['Connect the key or tap it over NFC,','then confirm the sign-in prompt.'],['The key signs the challenge.','A PIN or biometric may be required.'],['Check for a listed model and an','attested registration in the guide.']]}
}

def text(x,y,value,size=22,color='#20324a',w=500,extra=''):
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{w}" {extra}>{E(value)}</text>'
def rect(x,y,w,h,fill,r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'
def lines(x,y,a,sz=23,dy=32,color='#263a51',w=500):
    return ''.join(text(x,y+i*dy,ln,sz,color,w) for i,ln in enumerate(a))
def eyebrow(x,y,v,color):
    return text(x,y,v,16,color,700,'letter-spacing="1.7"')
def draw(k,lang,n):
    de=lang=='de'
    title,unlock,key,fit=DATA[k][lang]
    label=' '.join(title).replace('- ','-')
    photo=base64.b64encode((root/'assets/methods'/f'{k}.webp').read_bytes()).decode()
    w,h=1440,880
    s=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-labelledby="title desc" xml:lang="{lang}" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><title id="title">{E(label)}</title><desc id="desc">{E(" ".join(unlock+key+fit))}</desc>'
    s+='<defs><clipPath id="crop"><rect x="44" y="115" width="763" height="552" rx="18"/></clipPath></defs>'
    s+=rect(0,0,w,h,'#f1f3f5')+rect(0,0,w,78,'#11233c')
    s+=rect(44,37,44,4,'#98e6dc',2)+eyebrow(110,46,'FRANK.CLOUD   /   AUTHGUIDANCE','#eaf3ff')
    s+=text(1395,46,('ANMELDEMETHODEN' if de else 'SIGN-IN METHODS')+f'    /    0{n} OF 04'.replace(' OF ',' / '),16,'#c7d9e8',700,'text-anchor="end" letter-spacing="1.7"')
    s+=f'<image x="44" y="115" width="763" height="552" preserveAspectRatio="xMidYMid slice" clip-path="url(#crop)" xlink:href="data:image/webp;base64,{photo}"/>'
    s+=eyebrow(850,163,'PHISHINGRESISTENTE MFA' if de else 'PHISHING-RESISTANT MFA','#006956')
    size=49 if k=='key' and de else 57
    s+=lines(846,248,title,size,65,'#12243c',700)
    for y,small,rows in [(380,('LOKALE FREIGABE' if de else 'LOCAL VERIFICATION'),unlock),(530,('ANMELDUNG' if de else 'SIGN-IN'),key)]:
        s+=rect(849,y-18,38,3,'#26718a')+eyebrow(849,y+15,small,'#456071')+lines(849,y+59,rows,24,33)
    s+=rect(44,702,1352,134,'#152a44',16)
    s+=eyebrow(76,747,'LIVE-PILOT   /   APP B' if de else 'LIVE PILOT   /   APP B','#a9e7d4')
    s+=text(75,795,'Für die integrierte Stärke geeignet' if de else 'Eligible for the built-in strength',28,'#ffffff',700)
    s+=rect(698,724,1,87,'#506478')
    s+=eyebrow(730,744,'BEISPIEL   /   NUR FIDO2-HARDWARE' if de else 'EXAMPLE   /   FIDO2 HARDWARE ONLY','#f1cd9b')
    s+=lines(730,783 if len(fit)>1 else 795,fit,23,29,'#ffffff',500)
    s+=text(45,863,'KI-generiertes Symbolbild  ·  Die Zielrichtlinie wird bei der Anmeldung ausgewertet.' if de else 'AI-generated illustration  ·  The target policy is evaluated at sign-in.',15,'#486073')
    return s+'</svg>\n'
def main():
    out.mkdir(exist_ok=True,parents=True)
    for i,k in enumerate(DATA,1):
        for lang in ('de','en'):(out/f'{k}-{lang}.svg').write_text(draw(k,lang,i))
if __name__=='__main__':main()
