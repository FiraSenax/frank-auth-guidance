"use strict";
(() => {
  const form = document.getElementById("wave-inputs");
  if (!form) return;
  const format = new Intl.NumberFormat("en", {maximumFractionDigits: 1});
  const result = document.getElementById("wave-result");
  function estimate() {
    if (!form.checkValidity()) {
      result.textContent = "Enter a valid value in each field.";
      return;
    }
    const users = form.elements.users.valueAsNumber;
    const minutes = form.elements.minutes.valueAsNumber;
    const repeats = form.elements.repeats.valueAsNumber;
    const journeys = users * (1 + repeats / 100) / minutes;
    result.textContent = `${format.format(journeys)} complete journeys per minute · about ${format.format(journeys * 2)} app sign-ins per minute`;
  }
  form.addEventListener("input", estimate);
  form.addEventListener("submit", event => event.preventDefault());
  estimate();
})();
