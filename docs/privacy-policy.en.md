# Privacy Policy

Planfix Scenario Watcher is a narrow-purpose browser extension that helps a
local Planfix Field Exporter application update its local scenario index after a
user saves a Planfix scenario.

## Data handled by the extension

When a user saves a Planfix scenario, the extension sends the scenario URL and
basic event metadata to a local Native Messaging host installed on the same
computer.

Example fields:

- scenario URL;
- Planfix account subdomain;
- detected timestamp;
- extension version.

## Data not collected

The extension does not collect, store, or transmit:

- Planfix tokens;
- cookies;
- session identifiers;
- page HTML;
- HAR files;
- scenario contents;
- browsing history outside matching Planfix pages.

## Data sharing

The extension does not send data to the developer, Google, or any external
server controlled by the developer. Events are written locally to:

```text
%APPDATA%\Planfix Field Exporter\pending_scenario_updates.jsonl
```

## Permissions

The extension uses access to `https://*.planfix.ru/*` only to detect scenario
save events on Planfix pages. It uses Native Messaging only to pass the saved
scenario URL to the local Native Messaging host.

## Contact

Project repository:

```text
https://github.com/Micmic1975/planfix-scenario-watcher-extension
```
