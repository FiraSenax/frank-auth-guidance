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
  "hello-before": {
    methods: [password, push],
    detail: "This fictional employee signs in to the PC with a password and uses Authenticator push for work. Windows Hello for Business has not been set up on this PC.",
    next: "Ask endpoint support to check the Hello policy and provisioning prerequisites. Set up the work PIN when prompted and try Hello from this PC. An approved FIDO2 key is another option if the target policy accepts it.",
    pair: "hello-policy", pairLabel: "See the PC after Hello setup", guide: "windows"
  },
  "hello-policy": {
    methods: [hello, password],
    detail: "This employee completed Hello provisioning on the Windows PC after IT assigned the policy.",
    next: "Sign in to app B from that PC. A Hello registration can satisfy the built-in phishing-resistant strength. A hardware-key-only policy would require an approved key.",
    pair: "hello-before", pairLabel: "See the PC before Hello setup", guide: "windows"
  },
  "mac-migration": {
    methods: [push, password],
    detail: "This fictional Mac uses password-based Platform SSO. The pilot account has an Authenticator registration and a password.",
    next: "Assign a Secure Enclave Platform SSO profile to the pilot Mac. Changing the authentication method triggers re-registration. Complete it on the Mac and reopen the method inventory.",
    pair: "mac-enrolled", pairLabel: "See the registered Mac", guide: "mac"
  },
  "mac-enrolled": {
    methods: [macCredential, push, password],
    detail: "The same fictional account completed registration with the Secure Enclave profile on its Mac.",
    next: "The inventory now includes the macOS platform credential. Try it from this Mac in app B, then match the sign-in event to the policy.",
    pair: "mac-migration", pairLabel: "See the earlier Mac profile", guide: "mac"
  },
  "phone-signin": {
    methods: [push, password],
    detail: "This fictional user already uses passwordless Phone Sign-in. The app registration is visible. The user described the sign-in mode.",
    next: "Phone Sign-in can satisfy passwordless MFA. App B requires phishing-resistant MFA. With these registrations the user still needs an eligible method. Register a passkey for this work account in Authenticator and compare the inventory.",
    pair: "phone-enrolled", pairLabel: "See the same account after enrollment", guide: "phone"
  },
  "phone-enrolled": {
    methods: [pass, push, password],
    detail: "The same fictional user added a device-bound passkey in Authenticator. The earlier app registration is still present.",
    next: "Choose the passkey when app B offers a method picker. The added registration is a candidate. The applied policy and Authentication Details on B’s sign-in event show what happened.",
    pair: "phone-signin", pairLabel: "See the account before enrollment", guide: "phone"
  },
  "try-key": {
    methods: [fido, hello],
    detail: "This fictional user brought a security key and also uses Hello. Graph reports a generic FIDO2 registration and a Hello credential.",
    next: "Open app B and choose the security key if prompted. Match the event by app and correlation ID. If Authentication Details says “Previously satisfied”, record that Entra reused earlier evidence. A fresh key touch is still unverified.",
    guide: "key"
  }
};
const demoUrl = "?example";
const page = "checker.html";
const login = "login";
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
    const title=m.name;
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
    head.append(caption);row.append(head,element("p",info));
    for(const item of m.credentials || []){
      const fields=[item.label,item.model,item.registered && "Registered "+item.registered].filter(Boolean);
      if(fields.length)row.append(element("p",fields.join(" · "),"credential-detail"));
    }
    const fit=m.fit === "candidate" ?
      (keysOnly?"Approved model with attested registration. Try this key.":"Candidate for the test") :
      m.fit==="outside" ? (keysOnly && assurance==="pra"?"Outside the approved key models":"Cannot satisfy this strength") :
      assurance==="pra" && keysOnly ? "Model or attestation unverified" : "Eligibility unknown";
    row.append(element("p",fit,"fit"));list.append(row);
  }
  return list;
}

function showResult(data,keysOnly=false) {
  byId("result").hidden=false;
  byId("evidence").textContent=data.session.detail;
  const inventory=byId("inventory");
  inventory.replaceChildren();
  byId("inventory-label").textContent="Registered methods";
  if(data.inventory.status==="not-requested"){
    byId("inventory-label").textContent="Data access";
    inventory.append(element("p","Only app A can read your method inventory. Return to the guide for that view."));
  } else if(data.inventory.status!=="available"){
    inventory.append(element("p","The method inventory could not be read. Your methods remain unassessed. Try signing in again."));
    if(data.inventory.issue)inventory.append(element("small",data.inventory.issue));
  } else if(!data.inventory.methods.length && !data.inventory.hiddenCount){
    inventory.append(element("p","Graph returned no supported records. Review your security info before choosing a method."));
  } else {
    inventory.append(element("p","Test requirement"+" · "+headings[keysOnly?"keys":"broad"],"target-label"),methodList(data.inventory.methods,keysOnly));
    if(data.inventory.excluded?.length){
      const extra=element("details");extra.append(element("summary","Methods outside the guide selection"+" ("+data.inventory.hiddenCount+")"),methodList(data.inventory.excluded,keysOnly));inventory.append(extra);
    }
    inventory.append(element("p", "A candidate is worth trying. Entra evaluates the policy when you sign in to the test app."));
  }
  if(data.session.status==="confirmed" && data.session.activationUrl){
    const url=new URL(data.session.activationUrl);
    if(url.protocol==="https:")inventory.append(link("Review the enforcement request",url.href,"button"));
  }
  if(data.openedUtc && data.reference){
    const review=element("details");
    review.append(element("summary","Find this sign-in in Entra"),element("p","Session opened at "+data.openedUtc+". Match the account, app and correlation ID in the sign-in logs."),element("code",data.reference));
    inventory.append(review);
  }
}
function showExample() {
  byId("mode").textContent="Example · fictional account";
  byId("offline-intro").hidden=false;byId("sample-controls").hidden=false;
  const field=byId("scenario");
  function render() {
    const value = field.value;
    const rehearsal = rehearsalCases[value];
    const records = rehearsal?.methods ?? examples[value];
    const detail = rehearsal?.detail ?? (value === "push"
      ? "This fictional session reports MFA. The method used is unspecified."
      : "This example shows registrations. No sign-in was performed.");
    showResult({session: {detail}, inventory: {status: records ? "available" : "unavailable", methods: records ?? []}}, value === "hardware");

    const step = byId("rehearsal-step");
    step.replaceChildren();
    step.hidden = !rehearsal;
    if (rehearsal) {
      step.append(element("h3", "What to try next"), element("p", rehearsal.next));
      const actions = element("div", null, "actions");
      if (rehearsal.pair) {
        const partner = new URLSearchParams({example: "", scenario: rehearsal.pair});

        actions.append(link(rehearsal.pairLabel, "checker.html?" + partner, "button primary"));
      }
      actions.append(link("Open the setup guide", "guides.html#" + rehearsal.guide));
      step.append(actions);
    }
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
const sample=()=>link("View an example",demoUrl,"button secondary");
const retry=()=>link("Retry",page,"button primary");
async function start(){
  if(document.documentElement.hasAttribute("data-static-demo") || location.protocol==="file:" || query.has("example"))return showExample();
  let config;
  try{
    const response=await fetch("api/config",{cache:"no-store"});
    if(response.status===404)return showExample();
    if(response.ok && response.headers.get("content-type")?.includes("application/json"))config=await response.json();
  }catch{/* A failed request never yields a positive result. */}
  if(config?.live===false)return showExample();
  if(config?.live!==true){
    byId("mode").textContent="Connection unavailable";
    liveIntro("Could not reach the checker","No account has been assessed.",retry(),sample());return;
  }
  const paired=["guide","proof"].includes(config.role);
  const proof=config.role==="proof";
  const keysOnly=config.profile?.target==="securityKeys";
  if(paired){
    byId("stage").textContent=proof?"App B / "+headings[keysOnly?"keys":"broad"]:"App A / Multifactor authentication";
    byId("check-title").replaceChildren(document.createTextNode(proof?"Try the ":"Explore your "),element("em",proof?"stronger policy.":"methods."));
    byId("check-lead").textContent=proof?"Start a sign-in to the second app. Entra evaluates the policies assigned to this resource.":"See how each registration protects you from phishing and which methods you can try in app B.";
  }
  byId("mode").textContent=paired?"Live · assigned pilot account":"Live · work account";
  byId("offline-intro").hidden=true;byId("result").hidden=true;
  try{
    const response=await fetch("api/readiness",{cache:"no-store"});
    if(response.status===401){
      liveIntro(proof?"Open the test app":"Check your account",
        proof?"Sign in with the assigned account. Entra may ask for a qualifying method or accept an earlier sign-in.":
          "With delegated UserAuthenticationMethod.Read, this guide reads supported registrations from your own account in Microsoft Graph.",
        link("Sign in with Microsoft",login,"button primary"),sample());return;
    }
    if(!response.ok)throw new Error();
    const data=await response.json();
    const manage=link("Manage my methods","https://mysignins.microsoft.com/security-info");
    if(paired){
      const peer=new URL(config.peer);
      if(peer.protocol!=="https:" || peer.origin===location.origin || data.role!==config.role)throw new Error();
      liveIntro(proof?"Test app reached":"Guide opened",
        proof?"Your sign-in to app B completed. Check the policy result in Entra before recording a rollout decision.":"Review the methods below. Try app B when you have a suitable credential with you.",
        link(proof?"Return to the guide":"Try the test app",peer.origin+"/"+page,"button primary"),
        link("Sign in again",login,"button secondary"),...(proof?[]:[manage]),link("Sign out here","logout"));
      showResult(data,keysOnly);return;
    }
    const actions=[];
    if(config.checkAvailable)actions.push(link("Run phishing-resistant check","login?check=1","button primary"));
    actions.push(manage,link("Sign out","logout"));
    liveIntro(data.session.status==="confirmed"?"Requirement satisfied":"Your sign-in result",data.session.status==="confirmed"?"The configured authentication context is present in this session.":"The checker could not confirm the configured phishing-resistant requirement for this session.",...actions);
    showResult(data,keysOnly);
  }catch{
    byId("result").hidden=true;
    liveIntro("The readout is unavailable","Try opening the checker again.",retry(),sample());
  }
}
window.addEventListener("pageshow",event=>{if(event.persisted && location.protocol!=="file:")location.reload()});
start();
