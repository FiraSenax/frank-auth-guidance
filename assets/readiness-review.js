"use strict";
(async () => {
  const panel = document.getElementById("critical");
  if (!panel) return;
  const picker = panel.querySelector("#review-profile");
  const fields = panel.querySelector("#review-fields");
  const result = panel.querySelector("output");

  try {
    const response = await fetch("assets/readiness-profiles.json");
    if (!response.ok) throw new Error("Profile unavailable");
    const {checks, profiles} = await response.json();
    if (!Array.isArray(profiles) || !profiles.length || !profiles.every(profile =>
      typeof profile.id === "string" && typeof profile.label === "string" &&
      Array.isArray(profile.checks) && profile.checks.length > 0 &&
      profile.checks.every(id => Object.hasOwn(checks, id) && typeof checks[id] === "string"))) {
      throw new Error("Invalid readiness configuration");
    }
    for (const profile of profiles) picker.add(new Option(profile.label, profile.id));
    const requested = new URLSearchParams(location.search).get("review");
    picker.value = profiles.find(profile => profile.id === requested)?.id ?? profiles[0].id;

    function summarize() {
      const decisions = [...fields.querySelectorAll("select")].map(select => select.value);
      const gaps = decisions.filter(value => value === "gap").length;
      const open = decisions.filter(value => value === "unknown").length;
      if (gaps) result.textContent = `Readiness blocked · ${gaps} gap(s), ${open} item(s) awaiting evidence.`;
      else if (open) result.textContent = `Evidence pending · ${open} of ${decisions.length} items await review.`;
      else result.textContent = "Reviewer marked all items as matched. This records a local rehearsal decision.";
    }
    function render() {
      fields.replaceChildren();
      const profile = profiles.find(item => item.id === picker.value);
      for (const id of profile.checks) {
        const label = document.createElement("label");
        label.className = "select-label";
        label.textContent = checks[id];
        const select = document.createElement("select");
        select.name = id;
        select.add(new Option("Awaiting evidence", "unknown"));
        select.add(new Option("Matches reviewed evidence", "match"));
        select.add(new Option("Gap found", "gap"));
        label.append(select);
        fields.append(label);
      }
      summarize();
    }
    picker.addEventListener("change", render);
    fields.addEventListener("change", summarize);
    render();
    panel.querySelector("form").hidden = false;
  } catch {
    result.textContent = "Open this guide over HTTPS or local HTTP to load the example evidence profiles.";
  }
})();
