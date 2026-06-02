# Chrome Web Store Listing Draft

## Название

Planfix Scenario Watcher

## Краткое описание

Отслеживает сохранение сценариев Planfix и передаёт URL в локальную очередь.

## Подробное описание

Planfix Scenario Watcher помогает локальному приложению Planfix Field Exporter
поддерживать индекс сценариев в актуальном состоянии.

Когда пользователь вручную сохраняет сценарий Planfix, расширение определяет URL
сценария и передаёт его локальному Native Messaging host. Host записывает событие
в локальную очередь, а Planfix Field Exporter затем точечно обновляет только эти
сценарии без полного пересканирования аккаунта.

Расширение не читает и не сохраняет содержимое сценариев, HTML страниц, cookies,
session-id или токены Planfix.

## Категория

Developer Tools или Productivity.

## Разрешения

### `https://*.planfix.ru/*`

Нужно для работы только на страницах Planfix и определения факта сохранения
сценария.

### `nativeMessaging`

Нужно для передачи URL сохранённого сценария в локальный native-host.

### `webRequest`

Нужно для подтверждения успешного сетевого сохранения после нажатия кнопки
сохранения сценария.

## Privacy

Privacy policy:

```text
https://github.com/Micmic1975/planfix-scenario-watcher-extension/blob/main/docs/privacy-policy.en.md
```
