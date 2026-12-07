"use strict";
(() => {
  const form = document.getElementById("wave-inputs");
  if (!form) return;
  const de = document.documentElement.lang === "de";
  const format = new Intl.NumberFormat(de ? "de" : "en", {maximumFractionDigits: 1});
  const result = document.getElementById("wave-result");
  function estimate() {
    if (!form.checkValidity()) {
      result.textContent = de ? "Bitte gültige Werte für alle drei Felder eingeben." : "Enter a valid value in each field.";
      return;
    }
    const users = form.elements.users.valueAsNumber;
    const minutes = form.elements.minutes.valueAsNumber;
    const repeats = form.elements.repeats.valueAsNumber;
    const journeys = users * (1 + repeats / 100) / minutes;
    result.textContent = de
      ? `${format.format(journeys)} vollständige Tests pro Minute · ungefähr ${format.format(journeys * 2)} App-Anmeldungen pro Minute`
      : `${format.format(journeys)} complete journeys per minute · about ${format.format(journeys * 2)} app sign-ins per minute`;
  }
  form.addEventListener("input", estimate);
  form.addEventListener("submit", event => event.preventDefault());
  estimate();
})();
