# Planfix Scenario Watcher Extension 0.1.0

## Что входит

- Расширение Chrome/Edge/Comet/Yandex на Manifest V3.
- Native Messaging host для записи URL сохранённых сценариев в локальную очередь.
- Поддержка регистрации native-host для Comet, Yandex, Chrome и Edge.
- Интерактивные `.bat`-установщики native-host для запуска двойным кликом.
- Тестовый скрипт проверки native-host без браузера.

## Очередь

События записываются в:

```text
%APPDATA%\Planfix Field Exporter\pending_scenario_updates.jsonl
```

В очередь попадает только URL сценария и служебные поля события. Токены, cookies,
HTML и содержимое сценариев не сохраняются.
