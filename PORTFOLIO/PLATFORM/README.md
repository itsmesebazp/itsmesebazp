# Equality Consultation platform

One learning app and one main website for every certificate program in the portfolio.

- `app/`: the learning platform (FastAPI + SQLite). Owner console, company admin dashboards, learner courses, auto-graded quizzes and finals, signed Certificates of Completion, public verification, email sign-in and invites.
- `programs.json`: which programs are hosted. Each points to a business folder (for example `../01_DPCERT_RESPONSIBLE_AI`) holding that program's `course/program.json`, lessons and question bank. See `app/programs.py` for the format.
- `site/build.py`: renders the main website (home page plus one page per program) as static files for Cloudflare Pages.
- `DEPLOY.md`: domain, Railway, Cloudflare and email setup. **Not deployed.**

How it fits together:
- A company can hold seats in several programs; seats are counted per program.
- A learner is one person per company. They are enrolled per program, and progress and certificates are kept separately for each.
- Certificate IDs look like `EC-AIG-2027-7KQ2MX`: brand, program code, year, random part.

Run locally (from `PORTFOLIO/PLATFORM`):
```
pip install -r app/requirements.txt
OWNER_KEY=choose-a-secret CERT_SIGNING_KEY=choose-another-secret uvicorn app.main:app --port 8000
python3 site/build.py --learn http://localhost:8000      # static main site into site/dist
python3 -m unittest discover -s tests
```
