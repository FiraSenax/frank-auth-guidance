"use strict";

const byId = (id) => document.getElementById(id);
const examples = {
  key: {
    session: { status: "confirmed", detail: "The example sign-in satisfied a policy requiring phishing-resistant MFA." },
    inventory: { status: "available", methods: [
      { name: "FIDO2 security key", kind: "key", resistant: true, count: 1 },
      { name: "Password", kind: "other", resistant: false, count: 1 }
    ] }
  },
  push: {
    session: { status: "unconfirmed", detail: "The example session reports MFA. There is too little evidence to identify which method satisfied it." },
    inventory: { status: "available", methods: [
      { name: "Windows Hello for Business", kind: "windows", resistant: true, count: 1 },
      { name: "Microsoft Authenticator app", kind: "other", resistant: false, count: 1 }
    ] }
  },
  missing: {
    session: { status: "unconfirmed", detail: "The example session contains no qualifying authentication context." },
    inventory: { status: "unavailable", methods: [] }
  }
};

function element(tag, value, cssClass) {
  const node = document.createElement(tag);
  if (value) node.textContent = value;
  if (cssClass) node.className = cssClass;
  return node;
}

function link(label, href, cssClass) {
  const anchor = element("a", label, cssClass);
  anchor.href = href;
  return anchor;
}

function methodList(methods) {
  const list = element("ul", null, "inventory");
  for (const method of methods) {
    const row = element("li");
    const kinds = ["windows", "mac", "phone", "key"];
    const name = element("strong", method.name);
    if (kinds.includes(method.kind)) {
      name.replaceChildren(link(method.name, "guides.html#" + method.kind, "text-link"));
    }
    row.append(name, element("span", method.count + (method.count === 1 ? " registration" : " registrations")));
    for (const item of method.credentials || []) {
      const fields = [item.label, item.model, item.registered && "Registered " + item.registered].filter(Boolean);
      if (fields.length) row.append(element("p", fields.join(" · "), "credential-detail"));
    }
    list.append(row);
  }
  return list;
}

function showResult(data) {
  byId("result").hidden = false;
  byId("evidence").textContent = data.session.detail;
  const inventory = byId("inventory");
  inventory.replaceChildren();
  if (data.inventory.status !== "available") {
    inventory.append(element("p", "The advisor could not read the method inventory. Your sign-in evidence is still shown above."));
  } else if (data.inventory.methods.length === 0) {
    inventory.append(element("p", "The account returned no method records."));
  } else {
    for (const resistant of [true, false]) {
      const methods = data.inventory.methods.filter((method) => method.resistant === resistant);
      if (methods.length) {
        inventory.append(element("h4", resistant ? "Phishing-resistant credentials" : "Other and recovery methods"), methodList(methods));
      }
    }
  }
  if (data.session.status === "confirmed" && data.session.activationUrl) {
    const url = new URL(data.session.activationUrl);
    if (url.protocol === "https:") inventory.append(link("Review the enforcement request", url.href, "button"));
  }
}

function showExample() {
  byId("sample-controls").hidden = false;
  byId("scenario").addEventListener("change", (event) => showResult(examples[event.target.value]));
  showResult(examples[byId("scenario").value]);
}

function liveIntro(title, copy, ...links) {
  const controls = byId("live-controls");
  controls.hidden = false;
  const actions = element("div", null, "actions");
  actions.append(...links);
  controls.replaceChildren(element("h2", title), element("p", copy), actions);
}

async function start() {
  if (location.protocol === "file:") return showExample();
  let config;
  try {
    const response = await fetch("api/config", { cache: "no-store" });
    if (response.ok && response.headers.get("content-type")?.includes("application/json")) config = await response.json();
  } catch { /* A static host also supports the self-contained examples. */ }
  if (!config?.live) return showExample();

  byId("mode").textContent = "Live · work account";
  byId("offline-intro").hidden = true;
  byId("result").hidden = true;
  try {
    const response = await fetch("api/readiness", { cache: "no-store" });
    if (response.status === 401) {
      liveIntro("Check your account", "Sign in with your work account to review your registered methods and the evidence returned for this session.",
        link("Sign in with Microsoft", "login", "button primary"));
      return;
    }
    if (!response.ok) throw new Error("Readout unavailable");
    const data = await response.json();
    const actions = [];
    if (config.checkAvailable) actions.push(link("Run phishing-resistant check", "login?check=1", "button primary"));
    actions.push(link("Manage methods", "https://mysignins.microsoft.com/security-info", "button secondary"), link("Sign out", "logout", "text-link"));
    liveIntro(data.session.status === "confirmed" ? "Requirement satisfied" : "Your sign-in result",
      data.session.status === "confirmed" ? "The configured authentication context is present in this session." : "The checker could not confirm the configured phishing-resistant requirement for this session.", ...actions);
    showResult(data);
  } catch {
    byId("result").hidden = true;
    liveIntro("The readout is unavailable", "Try opening the checker again. The setup guides are available while you wait.",
      link("Retry", "checker.html", "button primary"), link("Open setup guides", "guides.html", "button secondary"));
  }
}

window.addEventListener("pageshow", (event) => {
  if (event.persisted && location.protocol !== "file:") location.reload();
});
start();
