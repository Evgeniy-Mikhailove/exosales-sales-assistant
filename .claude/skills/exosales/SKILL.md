---
name: exosales
description: Use this skill to work with the ExoSales repository: run the local product module, generate demo packages, update README/docs, verify screenshots, and prepare GitHub publication without touching source reference folders.
---

# ExoSales Skill

## Purpose

This skill helps operate the `exosales-sales-assistant` repository.

ExoSales is a standalone sales assistant product that turns an anonymized meeting note into CRM summary, follow-up, next action and a presentation package. Reference folders are read-only and must not be edited.

## Safety Rules

- Do not edit `F:\Desktop\Claude+Codex-memory\02-Проекты\AI-интеграция-в-отдел-продаж`.
- Do not edit `F:\Desktop\ОБУЧЕНИЕ CLAUDE CODE ZEROCODER\Codex Поекты`.
- Do not copy real client transcripts, tokens, CRM IDs, phone numbers, emails, API keys, or private knowledge-base files into the repo.
- Use only anonymized demo data.
- Keep generated files in `output/`; do not commit `output/`.

## Main Commands

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\bootstrap.ps1
powershell -ExecutionPolicy Bypass -File .\tools\run.ps1
python .\tools\generate_demo.py
powershell -ExecutionPolicy Bypass -File .\tools\secret_scan.ps1
```

## Local URLs

- Landing: `http://127.0.0.1:8097`
- Product module: `http://127.0.0.1:8097/demo`
- Demo JSON: `http://127.0.0.1:8097/api/demo`

## Expected Workflow

1. Start the local server.
2. Open the landing.
3. Go to the product module.
4. Load the demo case.
5. Generate the package.
6. Verify that PPTX, JSON and TXT download links appear.
7. Run secret scan before GitHub publication.

## Files To Know

- `app/generator.py` - package generation and PPTX writer.
- `app/server.py` - local HTTP server.
- `landing/index.html` - product landing.
- `templates/demo.html` - working product interface.
- `data/demo/demo_payload.json` - anonymized demo input.
- `docs/PUBLIC_DESCRIPTION.md` - public product description.
