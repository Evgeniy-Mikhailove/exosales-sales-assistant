# ExoSales / ЭкзоПродажи

AI-экзоскелет отдела продаж, который помогает менеджеру после контакта с клиентом быстро собрать CRM-резюме, follow-up сообщение, next action и презентационный пакет.

ExoSales работает локально, использует обезличенные demo-данные и не требует доступа к CRM, клиентской базе или внешним платным сервисам. Проект можно показать как самостоятельный продуктовый прототип для пилота в B2B-продажах.

## Проблема

После звонка сделка часто теряет форму: менеджер долго пишет follow-up, CRM заполняется формально, следующий шаг не фиксируется, а РОП видит статус, но не понимает реальную ситуацию.

## Пользователь

- менеджер продаж B2B-услуг;
- РОП или собственник, которому нужен контроль качества сделок;
- команда, которая хочет проверить AI-помощника без CRM-интеграции и доступа к клиентской базе.

## Что умеет продукт

- показывает продуктовый лендинг ExoSales;
- открывает локальный рабочий модуль;
- принимает обезличенный конспект встречи;
- генерирует CRM-резюме;
- генерирует follow-up клиенту;
- формирует next action;
- создаёт `payload.json`, `crm_followup_blocks.txt` и PPTX-презентацию;
- содержит project skill для повторяемой работы с продуктом.

## Локальный запуск

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\bootstrap.ps1
powershell -ExecutionPolicy Bypass -File .\tools\run.ps1
```

Открыть в браузере:

```text
http://127.0.0.1:8097
```

Рабочий модуль:

```text
http://127.0.0.1:8097/demo
```

## Генерация пакета без браузера

```powershell
python .\tools\generate_demo.py
```

Результаты создаются в `output/`. Эта папка добавлена в `.gitignore`.

## Публичная ссылка без домена

Для временного внешнего доступа можно поднять Cloudflare Tunnel:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\start_public_tunnel.ps1
```

Скрипт запустит локальный ExoSales, создаст ссылку вида `https://...trycloudflare.com` и сохранит её в `public-url.txt`. Ссылка работает, пока включены локальный сервер и tunnel-процесс.

Остановить публичный доступ:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\stop_public_tunnel.ps1
```

## Публикация на GitHub

После авторизации GitHub CLI:

```powershell
gh auth login
powershell -ExecutionPolicy Bypass -File .\tools\publish_github.ps1
```

## Скриншоты

После запуска сервера:

```powershell
npm install
npm run screenshots
```

Скриншоты сохраняются в `images/`.

### Галерея

Лендинг:

![Лендинг ExoSales](images/landing-desktop.png)

Рабочий модуль до генерации:

![Рабочий модуль](images/demo-before.png)

Результат генерации:

![Результат генерации](images/demo-result.png)

Мобильный вид:

![Мобильный лендинг](images/landing-mobile.png)

## Безопасность данных

Проект не требует реальных персональных данных. Для демонстрации используются только обезличенные примеры.

Перед публикацией:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\secret_scan.ps1
```

## Структура

```text
landing/                 продуктовая витрина
app/                     локальный backend и генератор
templates/               HTML рабочего модуля
static/                  CSS и JS
data/demo/               анонимный demo payload
tools/                   запуск, генерация, скриншоты, secret scan
docs/                    продуктовые материалы и roadmap
.claude/skills/          project skill
```

## Планы развития

- подключить настоящий LLM-контур вместо rule-based логики;
- добавить режимы `/текст` и `/диалог`;
- сделать Telegram-бота;
- подключить n8n после проверки пользы;
- добавить dashboard для РОПа.
