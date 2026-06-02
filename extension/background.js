const NATIVE_HOST_NAME = "com.planfixtools.scenario_watcher";
const SAVE_WATCH_MS = 12000;
const pendingSavesByTabId = new Map();

function sendToNativeHost(event, sendResponse) {
  chrome.runtime.sendNativeMessage(NATIVE_HOST_NAME, event, (response) => {
    if (chrome.runtime.lastError) {
      sendResponse({
        ok: false,
        error: "native_host_error",
        message: chrome.runtime.lastError.message,
      });
      return;
    }

    sendResponse(response || { ok: false, error: "empty_native_response" });
  });
}

function isExpired(pending) {
  return !pending || Date.now() > pending.expiresAt;
}

function cleanupExpired() {
  const now = Date.now();
  for (const [tabId, pending] of pendingSavesByTabId.entries()) {
    if (now > pending.expiresAt) {
      pendingSavesByTabId.delete(tabId);
    }
  }
}

function tryFlushPending(tabId) {
  const pending = pendingSavesByTabId.get(tabId);
  if (isExpired(pending)) {
    pendingSavesByTabId.delete(tabId);
    return;
  }

  if (!pending.networkCompleted || !pending.event) {
    return;
  }

  pendingSavesByTabId.delete(tabId);
  chrome.runtime.sendNativeMessage(NATIVE_HOST_NAME, pending.event, (response) => {
    if (chrome.runtime.lastError) {
      console.warn("[Planfix Scenario Watcher] Native message failed:", chrome.runtime.lastError.message);
      return;
    }
    if (!response || response.ok !== true) {
      console.warn("[Planfix Scenario Watcher] Native host rejected event:", response);
    }
  });
}

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  cleanupExpired();

  const tabId = _sender && _sender.tab ? _sender.tab.id : undefined;

  if (!message || !message.action) {
    return false;
  }

  if (message.action === "scenario_saved") {
    sendToNativeHost(message, sendResponse);
    return true;
  }

  if (typeof tabId !== "number") {
    sendResponse({ ok: false, error: "missing_tab_id" });
    return false;
  }

  if (message.action === "scenario_save_started") {
    pendingSavesByTabId.set(tabId, {
      event: message.event || null,
      networkCompleted: false,
      expiresAt: Date.now() + SAVE_WATCH_MS,
    });
    sendResponse({ ok: true, watching: true });
    return false;
  }

  if (message.action === "scenario_save_candidate") {
    const pending = pendingSavesByTabId.get(tabId) || {
      event: null,
      networkCompleted: false,
      expiresAt: Date.now() + SAVE_WATCH_MS,
    };
    pending.event = message.event || pending.event;
    pendingSavesByTabId.set(tabId, pending);
    tryFlushPending(tabId);
    sendResponse({ ok: true, candidateStored: true });
    return false;
  }

  return false;
});

chrome.webRequest.onCompleted.addListener(
  (details) => {
    cleanupExpired();

    if (
      details.tabId < 0 ||
      details.statusCode < 200 ||
      details.statusCode >= 300 ||
      details.method === "GET"
    ) {
      return;
    }

    const pending = pendingSavesByTabId.get(details.tabId);
    if (isExpired(pending)) {
      pendingSavesByTabId.delete(details.tabId);
      return;
    }

    pending.networkCompleted = true;
    pendingSavesByTabId.set(details.tabId, pending);
    tryFlushPending(details.tabId);
  },
  { urls: ["https://*.planfix.ru/*"] }
);
