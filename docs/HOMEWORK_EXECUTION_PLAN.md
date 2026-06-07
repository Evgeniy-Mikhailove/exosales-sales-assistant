# План выполнения домашнего задания

## Цель

Подготовить и опубликовать ExoSales как рабочий проект на GitHub: с локальным запуском, README, скриншотами, project skill и готовой ссылкой на репозиторий.

## 1. Выбрать рабочую задачу

Задача: автоматизировать обработку контакта с клиентом для отдела продаж.

Что автоматизируем:

- фиксацию итогов встречи;
- CRM-резюме;
- follow-up клиенту;
- next action;
- подготовку презентационного пакета.

## 2. Оформить описание проекта

Готовые материалы:

- `README.md`
- `docs/PROJECT_DESCRIPTION.md`
- `docs/PUBLIC_DESCRIPTION.md`
- `docs/PRODUCT_DEMO_SCRIPT.md`
- `docs/ROADMAP.md`
- `docs/ZEROCODER_FORM_ANSWERS.md`

## 3. Создать рабочую папку

Рабочая папка:

```text
exosales-sales-assistant
```

Внутри создана структура:

```text
landing/
app/
templates/
static/
data/demo/
tools/
docs/
images/
.claude/skills/exosales/
```

## 4. Набросать первую версию кода

Реализовано:

- локальный Python HTTP server;
- продуктовый лендинг;
- рабочий модуль генерации;
- API `/api/demo`;
- API `/api/generate`;
- генератор CRM/follow-up/next action;
- stdlib-only PPTX writer;
- скрипты запуска и проверки.

## 5. Запустить проект локально

Команда:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\run.ps1
```

Локальные адреса:

```text
http://127.0.0.1:8097
http://127.0.0.1:8097/demo
```

## 6. Подготовить README со скриншотами

Скриншоты уже созданы в `images/`:

- `landing-desktop.png`
- `demo-before.png`
- `demo-result.png`
- `landing-mobile.png`

README содержит описание, запуск, структуру, безопасность данных и галерею.

## 7. Сгенерировать project skill

Скилл находится здесь:

```text
.claude/skills/exosales/SKILL.md
```

После публикации ссылка на скилл будет:

```text
https://github.com/Evgeniy-Mikhailove/exosales-sales-assistant/tree/main/.claude/skills/exosales
```

## 8. Создать GitHub-репозиторий

Планируемое имя:

```text
exosales-sales-assistant
```

Команды после авторизации GitHub CLI:

```powershell
gh auth login
powershell -ExecutionPolicy Bypass -File .\tools\publish_github.ps1
```

## 9. Проверить публикацию

После публикации открыть:

```text
https://github.com/Evgeniy-Mikhailove/exosales-sales-assistant
```

Проверить:

- README отображается корректно;
- скриншоты видны;
- папка `.claude/skills/exosales` доступна;
- `output/`, `node_modules/`, логи и `public-url.txt` не опубликованы;
- secret scan чистый.

## 10. Отправить ссылку на домашнее задание

Готовый текст:

```text
Здравствуйте! Отправляю ссылку на проект ExoSales / ЭкзоПродажи:

https://github.com/Evgeniy-Mikhailove/exosales-sales-assistant

Проект включает локальный запуск, README со скриншотами, рабочий модуль генерации CRM/follow-up/next action и project skill.
```
