(() => {
  "use strict";
  if (location.origin !== "https://bifani.github.io") return;
  const root = document.getElementById("analytics-preferences");
  if (!root) return;
  const key = "portfolio-analytics-consent-v1";
  const allow = document.getElementById("analytics-allow");
  const reject = document.getElementById("analytics-reject");
  const settings = document.getElementById("analytics-settings");
  const description = document.getElementById("analytics-description");
  const counter = document.getElementById("analytics-counter");
  let choice = null;
  try { choice = localStorage.getItem(key); } catch (_) {}
  const showChoices = () => {
    allow.hidden = reject.hidden = description.hidden = false;
    settings.hidden = true;
  };
  const hideChoices = () => {
    allow.hidden = reject.hidden = description.hidden = true;
    settings.hidden = false;
  };
  const save = value => {
    try { localStorage.setItem(key, value); } catch (_) {}
  };
  let loaded = false;
  const load = () => {
    if (loaded) return;
    loaded = true;
    // The vendor snippet can use document.write. Isolate it in a sandboxed frame
    // without access to the parent document, cookies or local storage.
    const frame = document.createElement("iframe");
    frame.title = "ShinyStat website statistics";
    frame.setAttribute("sandbox", "allow-scripts");
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    frame.style.cssText = "border:0;width:100%;height:40px";
    const id = encodeURIComponent(root.dataset.shinystatId);
    frame.srcdoc = '<!doctype html><html lang="en"><meta charset="utf-8">' +
      '<meta name="referrer" content="strict-origin-when-cross-origin">' +
      '<body style="margin:0;text-align:center"><script src="https://codice.shinystat.com/cgi-bin/getcod.cgi?USER=' +
      id + '"><\/script></body></html>';
    counter.appendChild(frame);
  };
  root.hidden = false;
  if (choice === "allow") { hideChoices(); load(); }
  else if (choice === "reject") hideChoices();
  else showChoices();
  allow.addEventListener("click", () => { save("allow"); hideChoices(); load(); });
  reject.addEventListener("click", () => {
    save("reject");
    counter.replaceChildren();
    loaded = false;
    hideChoices();
  });
  settings.addEventListener("click", showChoices);
})();
