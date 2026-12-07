"use strict";
(async () => {
  const by = id => document.getElementById(id);
  const fields = ["windows", "mac", "phone", "key"];
  const human = { windows: "Windows Hello for Business", mac: "macOS platform credential", phone: "Authenticator passkey", key: "Passkeys & security keys" };
  const quiet = (node, visible) => { if (node) node.hidden = !visible; };
  const get = async path => {
    const res = await fetch(path, {cache:"no-store"});
    if (!res.ok) throw new Error("Profile unavailable");
    return await res.json();
  };
  const json = value => JSON.stringify(value, null, 2) + "\n";
  const form=by("profile-builder");
  try {
    const api=(location.protocol==="file:" || document.documentElement.hasAttribute("data-static-demo")) ? null : await fetch("api/config", {cache:"no-store"});
    const cfg=api?.ok ? await api.json() : null;
    const profile=cfg?.profile || await get("assets/method-profile.json");
    if (!Array.isArray(profile.visibleMethods)) throw new Error();
    for (const el of document.querySelectorAll("[data-method]")) quiet(el,profile.visibleMethods.includes(el.dataset.method));
    const inventory = by("inventory-link"), proof = by("test-link");
    if (inventory && proof && cfg?.live && cfg.peer && ["guide", "proof"].includes(cfg.role)) {
      const peerChecker = new URL("/checker.html", cfg.peer).href;
      inventory.href = cfg.role === "guide" ? "checker.html" : peerChecker;
      proof.href = cfg.role === "proof" ? "checker.html" : peerChecker;
    }
    if (profile.target==="securityKeys"){
      for (const el of document.querySelectorAll("[data-proofname]")) el.textContent="Approved FIDO2 key models";
      if(by("guide-notice")) by("guide-notice").textContent="This deployment limits the test to approved FIDO2 key models. Check the model list with your operator before enrolling.";
    }
    if(!form) return;
    const catalog=await get("assets/hardware-catalog.json");
    const editor=by("options-list"), label=by("options-title"), exportBtn=by("export-profile");
    const initial=profile.target==="securityKeys";
    const memories={broad: initial?fields.slice():profile.visibleMethods.slice(),keys:initial?profile.allowedAAGUIDs.slice():Object.keys(catalog).slice(0,1)};
    let mode = initial ? "keys" : "broad";
    let current;
    form.querySelector('[value="'+mode+'"]').checked=true;
    by("profile-note").textContent="Preview in your browser. The download is for a separate deployment. This page makes no changes in Entra.";
    function update(){
      const isKey=mode==="keys";
      const checked=Array.from(editor.querySelectorAll("input:checked")).map(el=>el.value);
      memories[mode]=checked;
      current={version:1, target:isKey?"securityKeys":"phishingResistantMfa", visibleMethods:isKey?["key"]:checked, allowedAAGUIDs:isKey?checked:[]};
      exportBtn.disabled=checked.length===0;
      const title=by("outcome-title"),method=by("hello-outcome"),key=by("key-outcome"),other=by("unknown-outcome");
      title.textContent=isKey ? "Approved key models" : "Phishing-resistant MFA";
      by("target-display").textContent=isKey?"Custom strength · FIDO2 + model list":"Built-in strength · Microsoft Entra";
      by("profile-result").src="assets/methods/"+(isKey?"key":"windows")+".webp";
      method.textContent=isKey?"Outside target":checked.includes("windows")?"Candidate":"Hidden in guide";
      key.textContent=!isKey ? checked.includes("key")?"Candidate":"Hidden in guide" : checked.includes("fa2b99dc-9e39-4257-8f92-4a30d23c4118")?"Candidate":"Outside target";
      other.textContent=isKey?"Unknown":checked.includes("key")?"Candidate":"Hidden in guide";
      by("selection-info").textContent=checked.length===0?"Select at least one option to export.":isKey?"The model list defines the custom strength for app B. A hardware candidate in the guide also needs an attested registration.":"These checkboxes filter the guide. App B keeps the full built-in phishing-resistant MFA strength.";
      by("profile-json").textContent=json(current);
    }
    function render(){
      const items=mode==="keys"?catalog:human;
      label.textContent=mode==="keys"?"Approved model IDs":"Visible method families";
      editor.replaceChildren();
      for(const [id,name] of Object.entries(items)){
        const row=document.createElement("label"),input=document.createElement("input"),span=document.createElement("span");
        input.type="checkbox";input.value=id;input.checked=memories[mode].includes(id);
        span.textContent=name;
        if(mode==="keys"){const code=document.createElement("small");code.textContent=id;span.append(code);}
        row.append(input,span);editor.append(row);input.addEventListener("change",update);
      }
      update();
    }
    form.querySelectorAll('[name="target"]').forEach(el=>el.addEventListener("change",()=>{mode=el.value;render();}));
    exportBtn.addEventListener("click",()=>{
      if(exportBtn.disabled) return;
      const url=URL.createObjectURL(new Blob([json(current)],{type:"application/json"}));
      const a=document.createElement("a");a.href=url;a.download="method-profile.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),5000);
    });
    render();form.hidden=false;
  } catch {
    if(by("profile-note"))by("profile-note").textContent="The profile editor needs the guide served over HTTP with its method catalog. No configuration has changed.";
  }
})();
