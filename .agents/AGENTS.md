# Afaf Grece Monorepo Rules

## Structure
- `backend/`: Django + Wagtail CMS + DRF (Python, Poetry/venv, PostgreSQL)
- `frontend/`: Astro + Tailwind CSS + Preact/React Islands (Node.js)

## Commands
- Backend dev: `cd backend && python manage.py runserver`
- Backend tests: `cd backend && pytest`
- Frontend dev: `cd frontend && npm run dev`
- Frontend check & build: `cd frontend && npx astro check && npm run build`

## Workflow
- Always explore and present an Implementation Plan before editing more than 2 files.
- Never commit `.env` files, database dumps, or local media uploads.