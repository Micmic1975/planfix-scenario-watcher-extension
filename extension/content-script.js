const PLANFIX_SAVE_WATCH_MS = 12000;
const PLANFIX_SAVE_POLL_MS = 400;
const PLANFIX_DEDUPE_MS = 5000;

let saveWatchUntil = 0;
let lastSentUrl = "";
let lastSentAt = 0;
let locationHref = window.location.href;

function scenarioFromLocation() {
  const url = new URL(window.location.href);

  if (url.protocol !== "https:" || !url.hostname.endsWith(".planfix.ru")) {
    return null;
  }

  if (url.searchParams.get("action") !== "triggers") {
    return null;
  }

  const processId = url.searchParams.get("id");
  const triggerId = url.searchParams.get("triggerid");

  if (!processId || !triggerId) {
    return null;
  }

  return {
    action: "scenario_saved",
    url: url.toString(),
    account: url.hostname.replace(/\.planfix\.ru$/i, ""),
    detectedAt: new Date().toISOString(),
    processId,
    processType: url.searchParams.get("type") || "0",
    triggerId,
    source: "browser_extension",
    browser: "chrome_or_edge",
    extensionVersion: chrome.runtime.getManifest().version,
  };
}

function isProbablySaveControl(target) {
  const element = target instanceof Element
    ? target.closest("button, input[type='button'], input[type='submit'], a, [role='button']")
    : null;

  if (!element) {
    return false;
  }

  const text = [
    element.textContent || "",
    element.getAttribute("value") || "",
    element.getAttribute("title") || "",
    element.getAttribute("aria-label") || "",
  ].join(" ").trim().toLowerCase();

  return /\b(save|apply|ok)\b/.test(text) || /сохран|примен|готово|ок/.test(text);
}

function beginSaveWatch() {
  saveWatchUntil = Date.now() + PLANFIX_SAVE_WATCH_MS;
  chrome.runtime.sendMessage({
    action: "scenario_save_started",
    event: scenarioFromLocation(),
  });
  pollScenarioUrlAfterSave();
}

function shouldSend(url) {
  const now = Date.now();
  if (url === lastSentUrl && now - lastSentAt < PLANFIX_DEDUPE_MS) {
    return false;
  }
  lastSentUrl = url;
  lastSentAt = now;
  return true;
}

function sendScenarioSavedIfReady() {
  const event = scenarioFromLocation();

  if (!event || !shouldSend(event.url)) {
    return;
  }

  chrome.runtime.sendMessage({
    action: "scenario_save_candidate",
    event,
  }, (response) => {
    if (chrome.runtime.lastError) {
      console.warn("[Planfix Scenario Watcher] Save candidate failed:", chrome.runtime.lastError.message);
      return;
    }
    if (!response || response.ok !== true) {
      console.warn("[Planfix Scenario Watcher] Save candidate rejected:", response);
    }
  });
}

function pollScenarioUrlAfterSave() {
  if (Date.now() > saveWatchUntil) {
    return;
  }

  const event = scenarioFromLocation();
  if (event) {
    sendScenarioSavedIfReady();
    return;
  }

  window.setTimeout(pollScenarioUrlAfterSave, PLANFIX_SAVE_POLL_MS);
}

function watchLocationChanges() {
  window.setInterval(() => {
    if (window.location.href === locationHref) {
      return;
    }
    locationHref = window.location.href;
    if (Date.now() <= saveWatchUntil) {
      sendScenarioSavedIfReady();
    }
  }, PLANFIX_SAVE_POLL_MS);
}

document.addEventListener("click", (event) => {
  if (isProbablySaveControl(event.target)) {
    beginSaveWatch();
  }
}, true);

watchLocationChanges();
