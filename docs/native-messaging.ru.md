# Native Messaging

## Назначение

Native Messaging Host принимает сообщения от расширения Chrome/Edge и записывает
валидные события сохранения сценариев Planfix в локальную очередь.

Host не обращается к Planfix и не запускает обновление индекса.

## Имя host

Предварительное имя:

```text
com.planfixtools.scenario_watcher
```

Имя может быть уточнено перед установкой.

## Входящее сообщение

```json
{
  "action": "scenario_saved",
  "url": "https://engineering.planfix.ru/?action=triggers&id=67818&type=0&triggerid=14392",
  "account": "engineering",
  "detectedAt": "2026-06-02T21:00:00+03:00"
}
```

## Проверки

Host должен проверить:

- `action` равно `scenario_saved`;
- URL использует `https`;
- host заканчивается на `.planfix.ru`;
- query содержит `action=triggers`;
- query содержит `id=<process_id>`;
- query содержит `triggerid=<trigger_id>`.

## Ответ

Успешная запись:

```json
{
  "ok": true,
  "queued": true
}
```

Ошибка:

```json
{
  "ok": false,
  "error": "invalid_url"
}
```

## Установка в Windows

Для установки нужны:

```text
native_host/
  planfix_scenario_watcher_host.py
  install_native_host.ps1
  uninstall_native_host.ps1
  manifest.edge.json
  manifest.chrome.json
```

Скрипт установки должен:

1. Определить абсолютный путь к host-программе.
2. Сформировать manifest с этим путём.
3. Записать путь manifest в реестр Chrome и/или Edge.
4. Учесть ID расширения в списке разрешённых origins.

На этапе разработки ID unpacked-расширения может меняться, поэтому установочный
сценарий должен позволять передать актуальный ID.
