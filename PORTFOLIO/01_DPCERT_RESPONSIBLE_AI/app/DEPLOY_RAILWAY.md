# Deploying Governed AI Academy on Railway

**Status:** prepared, **not deployed**. Deploy only after the owner approves going live.

## One-time setup (owner, in the Railway dashboard)
1. New Project → Deploy from GitHub repo → `itsmesebazp/itsmesebazp`, branch of your choice.
2. Service → Settings → **Root Directory**: `PORTFOLIO/01_DPCERT_RESPONSIBLE_AI`.
   Railway reads `railway.json` there (start command, health check at `/healthz`).
3. Service → **Volumes** → add a volume mounted at `/data`. SQLite lives here; without it, every deploy wipes all learners and certificates.
4. Service → **Variables**:

| Variable | Value |
|---|---|
| `DB_PATH` | `/data/academy.db` |
| `OWNER_KEY` | a long random secret (owner console at `/owner`) |
| `CERT_SIGNING_KEY` | a long random secret. **Never change it**: changing it makes every issued certificate fail verification. Store a copy offline. |
| `BASE_URL` | the public URL, e.g. `https://<service>.up.railway.app` or your custom domain (no trailing slash). Used in sign-in links, QR codes and LinkedIn links. |
| `CONTACT_EMAIL` | `equalityconsultation@gmail.com` |

Generate secrets with `python3 -c "import secrets; print(secrets.token_urlsafe(48))"`.

5. Settings → Networking → **Generate Domain** (or add a custom domain), then set `BASE_URL` to match and redeploy.

## Smoke test after deploy
1. `/healthz` returns `{"ok": true}`.
2. `/owner` → sign in with `OWNER_KEY` → create a test company with 2 seats.
3. Open the admin link → add yourself → open your learner link → pass module 1.
4. Check `/verify` works, then delete nothing: test data is harmless, or start a fresh volume before launch.

## Cost
Railway Hobby plan: usage-based with a small monthly minimum. Check current pricing on railway.com before subscribing.

## Backups
Download `/data/academy.db` regularly (Railway volume backups, or a scheduled copy). Certificates must stay verifiable for years.
