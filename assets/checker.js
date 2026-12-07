"use strict";

const byId = id => document.getElementById(id);
const example = (name, kind, assurance, fit) => ({name, kind, assurance, fit, count:1});
const hello = example("Windows Hello for Business", "windows", "pra","candidate");
const pass = example("Microsoft Authenticator passkey", "phone","pra","candidate");
const push = example("Microsoft Authenticator app registration", "other","nonPra","outside");
const fido = example("Passkey or FIDO2 security key", "key","pra","candidate");
const examples = {
  key:[pass, push, example("Recovery email","other","recovery","outside")],
  push:[hello, push, example("Phone verification","other","nonPra","outside")],
  hardware:[{...fido,credentials:[{model:"YubiKey 5 NFC"}]}, {...hello,fit:"outside"},{...fido,fit:"unknown"},push]
};
const password = example("Password", "other", "nonPra", "outside");
const macCredential = example("macOS platform credential", "mac", "pra", "candidate");
const rehearsalCases = {
  "hello-policy": {
    methods: [hello, password],
    detail: t("This employee completed Hello provisioning on the Windows PC after IT assigned the policy.", "Nach Zuweisung der Richtlinie hat die Person Windows Hello auf ihrem PC eingerichtet."),
    next: t("Sign in to app B from that PC. A Hello registration can satisfy the built-in phishing-resistant strength. A hardware-key-only policy would require an approved key.", "Öffne App B auf diesem PC. Hello kann die integrierte phishingresistente Stärke erfüllen. Eine Richtlinie nur für freigegebene Hardwareschlüssel verlangt einen passenden Schlüssel."),
    guide: "windows"
  },
  "mac-migration": {
    methods: [push, password],
    detail: t("This fictional Mac uses password-based Platform SSO. The pilot account has an Authenticator registration and a password.", "Dieser Beispiel-Mac verwendet kennwortbasiertes Platform SSO. Das Konto hat eine Authenticator-Registrierung und ein Kennwort."),
    next: t("Assign a Secure Enclave Platform SSO profile to the pilot Mac. Changing the authentication method triggers re-registration. Complete it on the Mac and reopen the method inventory.", "Weise dem Pilot-Mac ein Platform-SSO-Profil mit Secure Enclave zu. Der Methodenwechsel löst eine erneute Registrierung aus. Schließe sie am Mac ab und öffne den Methodenbestand erneut."),
    pair: "mac-enrolled", pairLabel: t("See the registered Mac", "Eingerichteten Mac ansehen"), guide: "mac"
  },
  "mac-enrolled": {
    methods: [macCredential, push, password],
    detail: t("The same fictional account completed registration with the Secure Enclave profile on its Mac.", "Dasselbe Beispielkonto hat die Registrierung mit dem Secure-Enclave-Profil am Mac abgeschlossen."),
    next: t("The inventory now includes the macOS platform credential. Try it from this Mac in app B, then match the sign-in event to the policy.", "Der Bestand enthält jetzt die macOS-Plattformanmeldedaten. Probiere sie am Mac in App B und gleiche das Anmeldeereignis mit der Richtlinie ab."),
    pair: "mac-migration", pairLabel: t("See the earlier Mac profile", "Früheres Mac-Profil ansehen"), guide: "mac"
  },
  "phone-signin": {
    methods: [push, password],
    detail: t("This fictional user already uses passwordless Phone Sign-in. The app registration is visible. The user described the sign-in mode.", "Dieses Beispielkonto nutzt bereits kennwortloses Phone Sign-in. Die App-Registrierung ist sichtbar. Die Angabe zum Anmeldemodus stammt von der Person."),
    next: t("Phone Sign-in can satisfy passwordless MFA. App B requires phishing-resistant MFA. With these registrations the user still needs an eligible method. Register a passkey for this work account in Authenticator and compare the inventory.", "Phone Sign-in kann kennwortlose MFA erfüllen. App B verlangt phishingresistente MFA. Für dieses Konto fehlt eine passende Registrierung. Richte in Authenticator einen Passkey für das Arbeitskonto ein und vergleiche den Bestand."),
    pair: "phone-enrolled", pairLabel: t("See the same account after enrollment", "Dasselbe Konto nach der Einrichtung ansehen"), guide: "phone"
  },
  "phone-enrolled": {
    methods: [pass, push, password],
    detail: t("The same fictional user added a device-bound passkey in Authenticator. The earlier app registration is still present.", "Dasselbe Beispielkonto hat in Authenticator einen gerätegebundenen Passkey hinzugefügt. Die frühere App-Registrierung ist weiterhin vorhanden."),
    next: t("Choose the passkey when app B offers a method picker. The added registration is a candidate. The applied policy and Authentication Details on B’s sign-in event show what happened.", "Wähle bei der Methodenauswahl von App B den Passkey. Die neue Registrierung kommt für den Test infrage. Die angewendete Richtlinie und die Authentifizierungsdetails des Ereignisses zeigen das Ergebnis."),
    pair: "phone-signin", pairLabel: t("See the account before enrollment", "Konto vor der Einrichtung ansehen"), guide: "phone"
  },
  "try-key": {
    methods: [fido, hello],
    detail: t("This fictional user brought a security key and also uses Hello. Graph reports a generic FIDO2 registration and a Hello credential.", "Die Person im Beispiel hat einen Sicherheitsschlüssel dabei und nutzt auch Hello. Graph meldet eine allgemeine FIDO2-Registrierung und einen Hello-Eintrag."),
    next: t("Open app B and choose the security key if prompted. Match the event by app and correlation ID. If Authentication Details says “Previously satisfied”, record that Entra reused earlier evidence. A fresh key touch is still unverified.", "Öffne App B und wähle den Sicherheitsschlüssel, sobald danach gefragt wird. Gleiche App und Korrelations-ID im Protokoll ab. Bei „Previously satisfied“ hat Entra einen früheren Nachweis verwendet. Eine neue Schlüsselberührung bleibt offen."),
    guide: "key"
  }
};
const demoUrl = "?example"+(german?"&lang=de":"");
const page = "checker.html"+langQuery;
const login = "login"+langQuery;
function element(tag,value,cls) {
  const el=document.createElement(tag);
  if(value)el.textContent=value;
  if(cls)el.className=cls;
  return el;
}
function link(label,href,cls="text-link") {
  const a=element("a", label, cls);a.href=href;return a;
}
function methodList(methods, keysOnly) {
  const list=element("ul",null,"methods-readout");
  for (const m of methods) {
    const info=Object.hasOwn(methodInfo,m.name)?methodInfo[m.name]:methodInfo["Other registration"];
    const title=german?info[0]:m.name;
    const assurance=Object.hasOwn(assuranceName,m.assurance)?m.assurance:"unknown";
    const row=element("li",null,"method-result "+assurance);
    const head=element("div",null,"method-head");
    const picture=m.kind==="key" && keysOnly && m.fit==="candidate" ? "key" :
      (Object.hasOwn(methodPicture,m.name) ? methodPicture[m.name] : null);
    if(picture){
      const image=element("img");image.src="assets/methods/"+picture+".webp";image.alt="";image.width=60;image.height=54;head.append(image);
    }
    const caption=element("div");
    caption.append(element("span",assuranceName[assurance],"assurance"),element("h4",title+(m.count>1?" × "+m.count:"")));
    head.append(caption);row.append(head,element("p",info[german?2:1]));
    for(const item of m.credentials || []){
      const fields=[item.label,item.model,item.registered && t("Registered ","Registriert am ")+item.registered].filter(Boolean);
      if(fields.length)row.append(element("p",fields.join(" · "),"credential-detail"));
    }
    const fit=m.fit === "candidate" ?
      (keysOnly?t("Approved model with attested registration. Try this key.","Freigegebenes Modell mit Attestierungsnachweis. Probiere diesen Schlüssel."):t("Candidate for the test","Für den Test geeignet")) :
      m.fit==="outside" ? (keysOnly && assurance==="pra"?t("Outside the approved key models","Gehört zu keinem freigegebenen Schlüsselmodell"):t("Cannot satisfy this strength","Erfüllt diese Stärke nicht")) :
      assurance==="pra" && keysOnly ? t("Model or attestation unverified","Modell oder Attestierung ungeklärt") : t("Eligibility unknown","Eignung ungeklärt");
    row.append(element("p",fit,"fit"));list.append(row);
  }
  return list;
}

function showResult(data,keysOnly=false) {
  byId("result").hidden=false;
  const details={
    "signed-in":"App A hat dich angemeldet. Der Bestand zeigt die bei deinem Konto registrierten Methoden. Starte App B für den Zugriffstest.",
    "target-reached":"App B hat dich angemeldet. Eine frühere Anmeldung kann die Anforderung erfüllt haben. Das Entra-Protokoll zeigt die ausgewertete Richtlinie."
  };
  byId("evidence").textContent=(german && details[data.session.status])||data.session.detail;
  const inventory=byId("inventory");
  inventory.replaceChildren();
  byId("inventory-label").textContent=t("Registered methods","Registrierte Anmeldemethoden");
  if(data.inventory.status==="not-requested"){
    byId("inventory-label").textContent=t("Data access","Datenzugriff");
    inventory.append(element("p",t("Only app A can read your method inventory. Return to the guide for that view.","Nur App A kann deine Methoden lesen. Öffne dafür die Übersicht in App A.")));
  } else if(data.inventory.status!=="available"){
    inventory.append(element("p",t("The method inventory could not be read. Your methods remain unassessed. Try signing in again.","Deine Methoden konnten nicht gelesen werden. Eine Bewertung ist daher offen. Melde dich erneut an.")));
    if(data.inventory.issue)inventory.append(element("small",data.inventory.issue));
  } else if(!data.inventory.methods.length && !data.inventory.hiddenCount){
    inventory.append(element("p",t("Graph returned no supported records. Review your security info before choosing a method.","Graph hat keine unterstützten Einträge geliefert. Prüfe deine Sicherheitsinformationen, bevor du eine Methode auswählst.")));
  } else {
    inventory.append(element("p",t("Test requirement","Testanforderung")+" · "+headings[keysOnly?"keys":"broad"],"target-label"),methodList(data.inventory.methods,keysOnly));
    if(data.inventory.excluded?.length){
      const extra=element("details");extra.append(element("summary",t("Methods outside the guide selection","Methoden außerhalb der Auswahl")+" ("+data.inventory.hiddenCount+")"),methodList(data.inventory.excluded,keysOnly));inventory.append(extra);
    }
    inventory.append(element("p", t("A candidate is worth trying. Entra evaluates the policy when you sign in to the test app.","Geeignete Methoden kannst du ausprobieren. Entra bewertet die Richtlinie bei der Anmeldung an der Test-App.")));
  }
  if(data.session.status==="confirmed" && data.session.activationUrl){
    const url=new URL(data.session.activationUrl);
    if(url.protocol==="https:")inventory.append(link(t("Review the enforcement request","Antrag prüfen"),url.href,"button"));
  }
  if(data.openedUtc && data.reference){
    const review=element("details");
    review.append(element("summary",t("Find this sign-in in Entra","Diese Anmeldung in Entra finden")),element("p",t("Session opened at ","Sitzungsbeginn ")+data.openedUtc+t(". Match the account, app and correlation ID in the sign-in logs.",". Vergleiche Konto, App und Korrelations-ID im Anmeldeprotokoll.")),element("code",data.reference));
    inventory.append(review);
  }
}
function showExample() {
  byId("mode").textContent=t("Example · fictional account","Beispiel · fiktives Konto");
  byId("offline-intro").hidden=false;byId("sample-controls").hidden=false;
  const field=byId("scenario");
  function render() {
    const value = field.value;
    const rehearsal = rehearsalCases[value];
    const records = rehearsal?.methods ?? examples[value];
    const detail = rehearsal?.detail ?? (value === "push"
      ? t("This fictional session reports MFA. The method used is unspecified.", "Die fiktive Sitzung meldet MFA. Die verwendete Methode bleibt offen.")
      : t("This example shows registrations. No sign-in was performed.", "Diese Ansicht zeigt Beispielregistrierungen. Es wurde keine Anmeldung durchgeführt."));
    showResult({session: {detail}, inventory: {status: records ? "available" : "unavailable", methods: records ?? []}}, value === "hardware");

    const step = byId("rehearsal-step");
    step.replaceChildren();
    step.hidden = !rehearsal;
    if (rehearsal) {
      step.append(element("h3", t("What to try next", "Dein nächster Schritt")), element("p", rehearsal.next));
      const actions = element("div", null, "actions");
      if (rehearsal.pair) {
        const partner = new URLSearchParams({example: "", scenario: rehearsal.pair});
        if (german) partner.set("lang", "de");
        actions.append(link(rehearsal.pairLabel, "checker.html?" + partner, "button primary"));
      }
      actions.append(link(t("Open the setup guide", "Einrichtung ansehen"), "guides.html#" + rehearsal.guide));
      step.append(actions);
    }
    const language = byId("language");
    const other = new URL(language.href);
    other.searchParams.set("scenario", value);
    language.href = other.href;
  }
  const requested = query.get("scenario");
  if (Array.from(field.options).some(option => option.value === requested)) field.value = requested;
  field.addEventListener("change", () => {
    if (location.protocol !== "file:") {
      const current = new URL(location.href);
      current.searchParams.set("example", "");
      current.searchParams.set("scenario", field.value);
      history.replaceState(null, "", current);
    }
    render();
  });
  render();
}
function liveIntro(title,copy,...links){
  const controls=byId("live-controls");
  controls.hidden=false;
  const actions=element("div",null,"actions");actions.append(...links);
  controls.replaceChildren(element("h2",title),element("p",copy),actions);
}
const sample=()=>link(t("View an example","Beispiel ansehen"),demoUrl,"button secondary");
const retry=()=>link(t("Retry","Erneut versuchen"),page,"button primary");
async function start(){
  setupLanguage();
  if(document.documentElement.hasAttribute("data-static-demo") || location.protocol==="file:" || query.has("example"))return showExample();
  let config;
  try{
    const response=await fetch("api/config",{cache:"no-store"});
    if(response.status===404)return showExample();
    if(response.ok && response.headers.get("content-type")?.includes("application/json"))config=await response.json();
  }catch{/* A failed request never yields a positive result. */}
  if(config?.live===false)return showExample();
  if(config?.live!==true){
    byId("mode").textContent=t("Connection unavailable","Verbindung fehlgeschlagen");
    liveIntro(t("Could not reach the checker","Prüfung nicht erreichbar"),t("No account has been assessed.","Es wurde kein Konto bewertet."),retry(),sample());return;
  }
  const paired=["guide","proof"].includes(config.role);
  const proof=config.role==="proof";
  const keysOnly=config.profile?.target==="securityKeys";
  if(paired){
    byId("stage").textContent=proof?"App B / "+headings[keysOnly?"keys":"broad"]:t("App A / Multifactor authentication","App A / Mehrstufige Authentifizierung");
    byId("check-title").replaceChildren(document.createTextNode(proof?t("Try the ","Prüfe deinen "):t("Explore your ","Prüfe deine ")),element("em",proof?t("stronger policy.","Zugriff."):t("methods.","Methoden.")));
    byId("check-lead").textContent=proof?t("Start a sign-in to the second app. Entra evaluates the policies assigned to this resource.","Melde dich an der zweiten App an. Entra prüft die Richtlinien für diese Ressource."):t("See how each registration protects you from phishing and which methods you can try in app B.","Erfahre, welche deiner Methoden phishingresistent sind und welche für App B infrage kommen.");
  }
  byId("mode").textContent=paired?t("Live · assigned pilot account","Live · zugewiesenes Pilotkonto"):t("Live · work account","Live · Geschäftskonto");
  byId("offline-intro").hidden=true;byId("result").hidden=true;
  try{
    const response=await fetch("api/readiness",{cache:"no-store"});
    if(response.status===401){
      liveIntro(proof?t("Open the test app","Test-App öffnen"):t("Check your account","Konto prüfen"),
        proof?t("Sign in with the assigned account. Entra may ask for a qualifying method or accept an earlier sign-in.","Melde dich mit dem Pilotkonto an. Entra kann eine passende Methode anfordern oder eine frühere Anmeldung anerkennen."):
          t("With delegated UserAuthenticationMethod.Read, this guide reads supported registrations from your own account in Microsoft Graph.","Mit der delegierten Berechtigung UserAuthenticationMethod.Read liest die App deine unterstützten Registrierungen in Microsoft Graph."),
        link(t("Sign in with Microsoft","Mit Microsoft anmelden"),login,"button primary"),sample());return;
    }
    if(!response.ok)throw new Error();
    const data=await response.json();
    const manage=link(t("Manage my methods","Meine Methoden verwalten"),"https://mysignins.microsoft.com/security-info");
    if(paired){
      const peer=new URL(config.peer);
      if(peer.protocol!=="https:" || peer.origin===location.origin || data.role!==config.role)throw new Error();
      liveIntro(proof?t("Test app reached","Test-App erreicht"):t("Guide opened","Deine Übersicht"),
        proof?t("Your sign-in to app B completed. Check the policy result in Entra before recording a rollout decision.","Die Anmeldung an App B war erfolgreich. Prüfe im Entra-Protokoll, welche Richtlinie angewendet wurde."):t("Review the methods below. Try app B when you have a suitable credential with you.","Prüfe unten deine Methoden. Sobald du eine geeignete Methode zur Hand hast, kannst du App B ausprobieren."),
        link(proof?t("Return to the guide","Zurück zu App A"):t("Try the test app","App B ausprobieren"),peer.origin+"/"+page,"button primary"),
        link(t("Sign in again","Erneut anmelden"),login,"button secondary"),...(proof?[]:[manage]),link(t("Sign out here","Hier abmelden"),"logout"));
      showResult(data,keysOnly);return;
    }
    const actions=[];
    if(config.checkAvailable)actions.push(link("Run phishing-resistant check","login?check=1","button primary"));
    actions.push(manage,link("Sign out","logout"));
    liveIntro(data.session.status==="confirmed"?"Requirement satisfied":"Your sign-in result",data.session.status==="confirmed"?"The configured authentication context is present in this session.":"The checker could not confirm the configured phishing-resistant requirement for this session.",...actions);
    showResult(data,keysOnly);
  }catch{
    byId("result").hidden=true;
    liveIntro(t("The readout is unavailable","Ergebnis nicht verfügbar"),t("Try opening the checker again.","Öffne die Prüfung erneut."),retry(),sample());
  }
}
window.addEventListener("pageshow",event=>{if(event.persisted && location.protocol!=="file:")location.reload()});
start();
