"use strict";
const query = new URLSearchParams(location.search);
const german = query.get("lang") === "de";
const langQuery = german ? "?lang=de" : "";
const t = (en, de) => german ? de : en;
const methodInfo = {
  "Windows Hello for Business": ["Windows Hello for Business", "Your PIN or biometric unlocks a key on your Windows device. The key proves your identity to Entra.", "PIN oder Biometrie entsperren den Schlüssel auf deinem Windows-Gerät. Mit diesem Schlüssel weist du dich gegenüber Entra aus."],
  "macOS platform credential": ["Plattformanmeldedaten für macOS", "Platform SSO can sign you in to Entra using a key protected by your Mac’s Secure Enclave.", "Mit Platform SSO kannst du dich über einen Schlüssel in der Secure Enclave deines Macs bei Entra anmelden."],
  "Microsoft Authenticator passkey": ["Passkey in Microsoft Authenticator", "Your phone signs a request bound to the genuine sign-in domain. Select the passkey in Authenticator.", "Dein Telefon signiert eine Anfrage für die echte Anmeldedomain. Wähle in Authenticator den Passkey."],
  "Passkey or FIDO2 security key": ["Passkey oder FIDO2-Sicherheitsschlüssel", "The credential signs a challenge for the domain it belongs to. A FIDO2 record alone leaves the form factor open.", "Der Schlüssel signiert eine Anfrage für die Domain, zu der er gehört. Ob es ein USB-Schlüssel ist, lässt der FIDO2-Eintrag allein offen."],
  "Microsoft Authenticator app registration": ["Microsoft Authenticator als App", "Approval by push, even with number matching, can be relayed. An Authenticator passkey has its own FIDO2 record.", "Eine Push-Freigabe lässt sich auch mit Zahlenabgleich weiterleiten. Ein Passkey in derselben App hat einen eigenen FIDO2-Eintrag."],
  "Password": ["Kennwort", "A copied password can be entered on another site. Try a passkey for a domain-bound sign-in.", "Ein kopiertes Kennwort lässt sich auf einer anderen Seite eingeben. Ein Passkey bindet die Anmeldung an die Domain."],
  "Phone verification": ["Telefon für SMS oder Anruf", "SMS codes and voice approvals can be relayed. A phone registration says nothing about a passkey on that phone.", "SMS-Codes und Anrufbestätigungen lassen sich weiterleiten. Ein Telefoneintrag gibt keine Auskunft über einen Passkey auf diesem Gerät."],
  "Software one-time code": ["Einmalcode aus einer App", "A time-based code can be entered on another site before it expires.", "Ein zeitgebundener Code lässt sich bis zum Ablauf auch auf einer fremden Seite eingeben."],
  "Hardware one-time code": ["Einmalcode von einem Hardwaretoken", "The token displays a transferable code. A FIDO2 key signs a request bound to the domain.", "Der Token zeigt einen übertragbaren Code an. Ein FIDO2-Schlüssel signiert eine an die Domain gebundene Anfrage."],
  "Recovery email": ["E-Mail zur Wiederherstellung", "This address helps you recover access. It cannot satisfy the phishing-resistant MFA strength.", "Die Adresse hilft dir bei der Wiederherstellung. Sie erfüllt die Stärke für phishingresistente MFA nicht."],
  "Temporary Access Pass": ["Temporärer Zugriffspass", "Use this time-limited pass to set up a stronger method. The pass itself is transferable.", "Mit dem befristeten Pass kannst du eine stärkere Methode einrichten. Der Pass selbst ist übertragbar."],
  "Other registration": ["Weitere Registrierung", "We cannot classify this record. Check Security info or ask your administrator.", "Dieser Eintrag lässt sich nicht sicher zuordnen. Prüfe deine Sicherheitsinformationen oder frage deinen Administrator."]
};
// A generic FIDO2 registration leaves the physical form factor open.
const methodPicture = Object.freeze({
  "Windows Hello for Business":"windows", "macOS platform credential":"mac",
  "Microsoft Authenticator passkey":"phone", "Microsoft Authenticator app registration":"push",
  "Password":"password", "Phone verification":"sms", "Software one-time code":"totp",
  "Hardware one-time code":"oath-token", "Recovery email":"recovery-email",
  "Temporary Access Pass":"tap"
});
const assuranceName = {
  pra: t("Phishing-resistant", "Phishingresistent"),
  nonPra: t("Not phishing-resistant", "Nicht phishingresistent"),
  recovery: t("Setup or recovery · no PRA", "Einrichtung oder Wiederherstellung · kein PRA"),
  unknown: t("Unclassified", "Einordnung offen")
};
const headings = {
  broad: t("Phishing-resistant MFA", "Phishingresistente MFA"),
  keys: t("Approved FIDO2 models", "Freigegebene FIDO2-Modelle")
};
function setupLanguage() {
  const language=document.getElementById("language");
  const params=new URLSearchParams(query);
  if(german) params.delete("lang"); else params.set("lang","de");
  language.href="checker.html"+(params.size?"?"+params:"");
  language.textContent=german?"English":"Deutsch";
  language.lang=german?"en":"de";
  if(!german) return;
  document.querySelector("main").lang="de";
  document.title="Meine Anmeldemethoden · frank.cloud";
  const copy = {
    "#stage":"Anmeldung prüfen", "#check-title":"Meine Anmeldemethoden",
    "#check-lead":"Prüfe für jede Methode, was sie gegen Phishing schützt und ob sie für die Test-App infrage kommt.",
    "#offline-intro h2":"Ein Beispielkonto erkunden",
    "#offline-intro p":"Alle Angaben sind fiktiv. Wechsle das Szenario und beobachte, wie sich die Empfehlung ändert.",
    "#sample-controls label":"Szenario", '#scenario [value=key]':"Passkey und Push in derselben App",
    '#scenario [value=push]':"Anmeldung mit MFA", '#scenario [value=hardware]':"Nur freigegebene FIDO2-Schlüssel",
    '#scenario [value=hello-policy]':"Windows nach der Hello-Richtlinie",
    '#scenario [value=mac-migration]':"Mac vor der Secure-Enclave-Migration",
    '#scenario [value=mac-enrolled]':"Mac nach der erneuten Registrierung",
    '#scenario [value=phone-signin]':"Authenticator nur mit Phone Sign-in",
    '#scenario [value=phone-enrolled]':"Dasselbe Handy nach der Passkey-Einrichtung",
    '#scenario [value=try-key]':"Vorhandenen Sicherheitsschlüssel testen",
    '#scenario [value=missing]':"Methoden konnten nicht gelesen werden",
    "#result h3":"Aussage zur Sitzung", "#inventory-label":"Registrierte Anmeldemethoden",
    ".check-aside .kicker":"So liest du das Ergebnis", ".check-aside h2":"Was bedeutet PRA?",
    ".check-aside h3:nth-of-type(1)":"Phishingresistente Anmeldung",
    ".check-aside h3:nth-of-type(1) + p":"Bei einem Passkey prüft der Browser die Domain. Der Schlüssel signiert die Anfrage des echten Dienstes. Eine gefälschte Domain kann diese Anmeldung nicht übernehmen.",
    ".check-aside h3:nth-of-type(2)":"Passt die Methode zum Ziel?",
    ".check-aside h3:nth-of-type(2) + p":"Windows Hello for Business ist phishingresistent. Verlangt App B ein bestimmtes FIDO2-Schlüsselmodell, brauchst du einen freigegebenen Schlüssel. Erst die Anmeldung prüft den Zugriff.",
    ".check-aside h3:nth-of-type(3)":"Welche Daten liest App A?",
    ".check-aside h3:nth-of-type(3) + p":"Microsoft Graph liefert unterstützte Registrierungen deines eigenen Kontos. Dazu nutzt App A UserAuthenticationMethod.Read im delegierten Zugriff. Der Bestand verrät nicht, womit du dich gerade angemeldet hast. Zertifikate für MFA lassen sich hier nicht zuverlässig erfassen.",
    ".check-aside a:nth-of-type(1)":"Richtlinien vergleichen ↗", ".check-aside a:nth-of-type(2)":"Methodenprofil erstellen ↗"
  };
  for(const [selector, text] of Object.entries(copy))document.querySelector(selector).textContent=text;
  document.querySelector(".check-aside img").alt="Sicherheitsschlüssel an einem Laptop.";
}
