# Survey Backend Test Console

Single-file developer dashboard for testing and exploring the FastAPI backend.

## Run

Serve the folder directly:

```bash
cd test-ui
python -m http.server 3000
```

Then open `http://localhost:3000`.

Or serve it through FastAPI at `http://localhost:8000/test-ui`.

## Configure test credentials

Open [`index.html`](./index.html) and update the `CONFIG.TEST_CREDENTIALS` block near the top of the script.

## Features

- Role simulator with quick-login buttons for common test accounts
- Generic API request builder for auth, users, surveys, questions, responses, sync, approvals, media, analytics, and translation
- Request history with replay and copy-as-curl
- JWT token inspector with expiry countdown
- Offline sync simulator for queued response batches
- Translation tester for translated text and translated survey inspection
- Analytics viewer with quick stat, GIS, and export actions
- Approval workflow tester with approve/reject shortcuts
- "Use this ID" helpers for reusing UUIDs returned by API responses

## Role simulator

- Open the `Auth` module
- Pick a role in the role simulator
- Use a quick-login button to prefill and send login
- Review the role access matrix for the selected role

## Offline sync simulator

- Open the `Sync` module
- Fill `survey_id`, `question_id`, answer text, and optional coordinates
- Use `Queue response` to add items locally
- Turn on `Simulate offline` to keep queueing without sending immediately
- Use `Sync now` to POST the full queue to `/api/v1/responses/sync-batch`

## Translation testing

- Open the `Translation` module
- Enter source text and choose languages
- Use `Auto-detect source` if you want the console to detect first
- Use `Translate` for text translation
- Enter a `survey_id` in the survey translation area to visually inspect translated survey content

## Keyboard shortcuts

- `Ctrl+Enter` -> Send current request
- `Ctrl+L` -> Focus base URL input
- `Ctrl+K` -> Toggle request history
- `Escape` -> Clear response panel
