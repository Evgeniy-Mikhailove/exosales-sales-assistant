---
name: "exosales"
description: "Use this skill when working with the ExoSales sales assistant product: run and verify the local app, generate anonymized CRM/follow-up/PPTX packages, update product materials, prepare GitHub publication, and protect source reference folders and sensitive data."
---

# ExoSales

## Purpose

ExoSales is a local AI sales assistant product. It turns an anonymized meeting note into a post-meeting package:

- CRM summary;
- follow-up message;
- next action;
- manager hint;
- PPTX, JSON and TXT output files.

Use this skill when the task involves improving, presenting, testing, publishing, or operating the `exosales-sales-assistant` repository.

## Product Positioning

Present ExoSales as a ready product prototype for B2B sales teams, not as a training artifact.

Recommended phrasing:

- "AI-экзоскелет отдела продаж"
- "локальный AI-ассистент для отдела продаж"
- "пакет после контакта с клиентом"
- "CRM-резюме, follow-up и next action"
- "пилот 3-7 дней на обезличенных материалах"

Avoid public wording that makes the product look unfinished, internal, or educational. Keep external pages, README, screenshots, generated packages, and product descriptions framed as ExoSales product materials.

Internal course materials may mention the learning context only in files explicitly created for submission forms, such as `docs/ZEROCODER_FORM_ANSWERS.md`.

## Safety Rules

Treat reference folders as read-only. Do not edit, delete, rename, or "improve" them:

- `F:\Desktop\Claude+Codex-memory\02-Проекты\AI-интеграция-в-отдел-продаж`
- `F:\Desktop\ОБУЧЕНИЕ CLAUDE CODE ZEROCODER\Codex Поекты`
- course folders under `F:\Desktop\ОБУЧЕНИЕ CLAUDE CODE ZEROCODER`

Do not copy into the repository:

- real client transcripts;
- phone numbers, emails, chat IDs, CRM IDs;
- API keys, tokens, passwords, private keys;
- private knowledge-base files;
- production CRM data;
- commercial secrets.

Use only anonymized or synthetic demo data. Generated files belong in `output/` and must not be committed.

## Repository Map

- `landing/` - product landing page.
- `templates/demo.html` - working product module UI.
- `static/` - frontend styles and JavaScript.
- `app/server.py` - local HTTP server.
- `app/generator.py` - CRM/follow-up/next action/PPTX generator.
- `data/demo/demo_payload.json` - anonymized demo input.
- `tools/` - bootstrap, run, screenshot, tunnel, publication and security scripts.
- `docs/` - product description, roadmap, demo script and form answers.
- `images/` - screenshots for README.
- `.claude/skills/exosales/SKILL.md` - this skill.

## Main Commands

Run from repository root:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\bootstrap.ps1
powershell -ExecutionPolicy Bypass -File .\tools\run.ps1
python .\tools\generate_demo.py
npm run screenshots
powershell -ExecutionPolicy Bypass -File .\tools\secret_scan.ps1
```

Public temporary link without buying a domain:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\start_public_tunnel.ps1
powershell -ExecutionPolicy Bypass -File .\tools\stop_public_tunnel.ps1
```

GitHub publication after CLI authentication:

```powershell
gh auth login
powershell -ExecutionPolicy Bypass -File .\tools\publish_github.ps1
```

## Local URLs

- Landing: `http://127.0.0.1:8097`
- Product module: `http://127.0.0.1:8097/demo`
- Demo JSON: `http://127.0.0.1:8097/api/demo`

## Standard Workflow

1. Inspect the request and decide whether it is about product copy, code, screenshots, package generation, GitHub, or public access.
2. Keep all changes inside `exosales-sales-assistant`.
3. If product text is edited, keep the public tone product-ready.
4. If generator logic is edited, run Python compilation and generate a demo package.
5. If UI or README screenshots are edited, start the local server and refresh screenshots.
6. Run `tools/secret_scan.ps1`.
7. Check public-facing files for internal course-style wording before publishing.
8. Commit only repository files. Do not commit `output/`, `node_modules/`, logs, or `public-url.txt`.

## Package Generation Expectations

When generating a demo package, the output should include:

- `output/<timestamp>/payload.json`
- `output/<timestamp>/crm_followup_blocks.txt`
- `output/<timestamp>/exosales_meeting_package.pptx`

The generated content should contain:

- client context;
- needs;
- pains;
- safe pilot format;
- concrete next action;
- follow-up message that can be sent after light editing;
- manager hint.

Use product-ready wording such as `Формат пилота` in generated user-facing text.

## Quality Checks

Before calling the project ready, verify:

- `python -m py_compile .\app\generator.py .\app\server.py .\tools\generate_demo.py`
- `powershell -ExecutionPolicy Bypass -File .\tools\bootstrap.ps1`
- `python .\tools\generate_demo.py`
- `powershell -ExecutionPolicy Bypass -File .\tools\secret_scan.ps1`
- landing opens at `/`;
- product module opens at `/demo`;
- `/api/demo` returns JSON;
- generated PPTX contains 6 slides and valid PPTX package structure;
- README screenshots exist in `images/`;
- public product files do not contain course-style wording.

## UI And Copy Guidance

The interface should feel like a compact B2B sales tool:

- practical;
- readable;
- restrained;
- focused on the post-meeting workflow.

Prefer operational labels over marketing fluff. Good labels:

- "Собрать пакет после встречи"
- "CRM-резюме"
- "Follow-up"
- "Next action"
- "Материал менеджера"
- "Готовый пакет"

Avoid visible explanations of how the UI works. The product should be self-evident.

## README And Submission Materials

README should be suitable for a public GitHub repository:

- product name;
- problem;
- user;
- features;
- local launch;
- screenshots;
- data safety;
- structure;
- roadmap.

Use `docs/ZEROCODER_FORM_ANSWERS.md` only for the publication questionnaire. It can mention the course because the form asks for that context. Keep the landing and README product-oriented.

## Public Link Rules

Cloudflare quick tunnel is acceptable for temporary review links:

- no domain purchase;
- no paid services;
- works while local server and `cloudflared` are running;
- URL may change after restart;
- do not enter real client data through the public link.

If a stable production URL is requested, ask for confirmation before using paid services, hosting, custom domains, or long-lived Cloudflare configuration.

## GitHub Publication Rules

Target repository:

```text
https://github.com/Evgeniy-Mikhailove/exosales-sales-assistant
```

Before pushing:

- run secret scan;
- confirm `.gitignore` excludes `output/`, `node_modules/`, logs and `public-url.txt`;
- confirm no private source folders were copied;
- confirm screenshots and skill are committed.

Expected skill URL after publication:

```text
https://github.com/Evgeniy-Mikhailove/exosales-sales-assistant/tree/main/.claude/skills/exosales
```

## Example User Requests This Skill Handles

- "Запусти ExoSales локально и проверь, что всё работает."
- "Обнови README и скриншоты."
- "Сгенерируй demo-пакет для клиента."
- "Подними временную публичную ссылку."
- "Подготовь ответы для анкеты Zerocoder."
- "Проверь проект перед публикацией на GitHub."
- "Доработай лендинг, но не трогай исходные папки."
