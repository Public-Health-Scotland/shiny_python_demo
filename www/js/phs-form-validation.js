(function () {
  "use strict";

  function getControl(rule) {
    return rule.querySelector(
      "input:not([type=hidden]):not([type=checkbox]), select, textarea"
    );
  }

  function ruleIsValid(rule) {
    const control = getControl(rule);
    if (!control) {
      return true;
    }

    const value = control.value == null ? "" : String(control.value).trim();
    if (rule.hasAttribute("data-phs-required") && value === "") {
      return false;
    }

    if (rule.hasAttribute("data-phs-email")) {
      const emailPattern =
        /^[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)+@phs\.scot$/i;
      if (!emailPattern.test(value)) {
        return false;
      }
    }

    if (control.type === "number" || control.type === "range") {
      if (value === "") {
        return false;
      }

      const number = Number(value);
      if (!Number.isFinite(number)) {
        return false;
      }

      const min = rule.dataset.phsMin;
      if (min !== undefined && number < Number(min)) {
        return false;
      }

      const max = rule.dataset.phsMax;
      if (max !== undefined && number > Number(max)) {
        return false;
      }
    }

    return true;
  }

  function updateForm(form) {
    const submit = form.querySelector("[data-phs-submit]");
    if (!submit) {
      return;
    }

    const rules = form.querySelectorAll(
      "[data-phs-required], [data-phs-min], [data-phs-max]"
    );
    const valid = Array.from(rules).every(ruleIsValid);

    submit.disabled = !valid;
    submit.setAttribute("aria-disabled", String(!valid));
  }

  function initializeForm(form) {
    if (form.dataset.phsValidationReady === "true") {
      updateForm(form);
      return;
    }

    form.dataset.phsValidationReady = "true";
    form.addEventListener("input", function () {
      updateForm(form);
    });
    form.addEventListener("change", function () {
      updateForm(form);
    });
    updateForm(form);
  }

  function initializeAll() {
    document.querySelectorAll("[data-phs-form]").forEach(initializeForm);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initializeAll);
  } else {
    initializeAll();
  }

  new MutationObserver(function (mutations) {
    if (
      mutations.some(function (mutation) {
        return mutation.addedNodes.length > 0;
      })
    ) {
      initializeAll();
    }
  }).observe(document.documentElement, { childList: true, subtree: true });
})();
