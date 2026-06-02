# Planfix Scenario Watcher Extension

Браузерное расширение и native-host для отслеживания ручного сохранения
сценариев Planfix.

## Цель

Проект помогает `Planfix Field Exporter` поддерживать локальный индекс сценариев
Planfix в актуальном состоянии без полного пересканирования аккаунта.

Поток MVP:

```text
Chrome/Edge Extension -> Native Messaging Host -> локальная очередь -> Planfix Field Exporter
```

Расширение фиксирует успешное сохранение или создание сценария в браузере и
передаёт в локальную очередь только URL сценария. Обновление индекса выполняет
основное приложение `Planfix Field Exporter`.

## Безопасность

Проект не должен сохранять или передавать:

- токены Planfix;
- cookies и session-id;
- HTML страниц;
- HAR;
- содержимое сценариев.

REST API Planfix не запрещён, но не является частью базового MVP. Если он
понадобится позже, решение должно быть оформлено отдельно с учётом безопасности.

## Структура

```text
docs/
  project-plan.ru.md
  native-messaging.ru.md
  test-plan.ru.md
extension/
  manifest.json
  background.js
  content-script.js
native_host/
  planfix_scenario_watcher_host.py
  install_native_host.ps1
  uninstall_native_host.ps1
  manifest.edge.json
  manifest.chrome.json
tests/
  fixtures/
```

## Установка в режиме разработки

1. Откройте `edge://extensions` или `chrome://extensions`.
2. Включите режим разработчика.
3. Нажмите `Load unpacked` / `Загрузить распакованное расширение`.
4. Выберите папку:

   ```text
   C:\PlanfixTools\planfix_scenario_watcher_extension\extension
   ```

5. Скопируйте ID установленного расширения.
6. Зарегистрируйте native-host.

   Простой вариант: дважды щёлкните файл:

   ```text
   native_host\install_native_host.bat
   ```

   Введите ID расширения и выберите браузер: `Comet`, `Yandex`, `Chrome`, `Edge`
   или `All`.

   PowerShell-вариант:

   ```powershell
   .\native_host\install_native_host.ps1 -ExtensionId <extension_id> -Browser Edge
   ```

   Поддерживаемые значения `-Browser`:

   ```text
   Comet
   Yandex
   Chrome
   Edge
   All
   ```

   `All` регистрирует native-host для всех четырёх браузеров.

Удаление регистрации:

```text
native_host\uninstall_native_host.bat
```

или:

```powershell
.\native_host\uninstall_native_host.ps1 -Browser Edge
```

## Локальная очередь

Native-host пишет события в файл:

```text
%APPDATA%\Planfix Field Exporter\pending_scenario_updates.jsonl
```

Одна строка JSONL соответствует одному событию сохранения сценария. Повторные
сохранения одного URL схлопываются на стороне native-host.

## Связанный проект

Основное приложение находится рядом:

```text
C:\PlanfixTools\planfix_field_exporter
```

Новая интеграция должна использовать существующую точечную обработку сценариев
по URL в `Planfix Field Exporter`, а не создавать второй независимый механизм
индексации.
