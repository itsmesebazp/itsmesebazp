# Operations audit (2026-12-17)

Owner asked for a full check of spend, processes and code, aimed at first sales by 31 Dec. Run with the claude-code-setup plugin (automation recommender) plus direct checks.

## What was checked and the result

| Area | Check | Result |
|---|---|---|
| Code | `PLATFORM` test suite | **49 passed** |
| Live platform | `/healthz`, `/ai-literacy`, `/ai-literacy/buy`, `/ai-governance/buy`, `/signin`, `/legal/terms` | All 200. Course page shows $129 / $99 / $79 and a working "Buy seats online" button |
| Checkout | Stripe live, webhook, Resend email | Verified earlier (2026-12-11); unchanged |
| **Buyer path from outreach** | Email link `equalityconsultation.com/training` | **Gap.** That page has no price and no Buy button, only "Ask about seats" contact forms. The page that can take a card is `learn.equalityconsultation.com/ai-literacy`. **Fix: point the email link there (owner approval needed, it changes the approved template).** |
| Outreach results | About 130 sent Dec 11–16 | 0 real replies so far; 3 bounces, 2 blocks (under 4%, fine) |
| Deliverability | SPF pass, DMARC fails alignment (free Gmail, no DKIM), 100/day plus the AI business | Spam-folder risk rises with volume. Google Workspace (DKIM) is the fix; **owner to decide** |
| Lead building | Was done inside model turns (slow, costly) | Moved to scripts in `01_…/data/leads/tools/` (`harvest.py`, `filt.py`, `addq.py`, `sparql.py`, `asa.py`). Daily runs should call these instead of browsing |
| Spend: scheduled runs | 6 daily send runs + 2 follow-up runs + PECB + docket check fire into one long session | Each run reloads a large conversation. Cheaper: lead finding by script (done), and a shorter `CLAUDE.md` (below) |
| Spend: memory file | `CLAUDE.md` decision log is long and loads every session | Candidate: move entries older than Dec 11 to `PORTFOLIO/DECISION_LOG_ARCHIVE.md`, keep standing rules and open threads. **Owner to decide** |
| Other projects | City Heard scheduled tasks (inbox check 3×/day, weekly scout and writer) | Not this project; not changed |

## Recommendations (from the plugin, applied to this repo)

- **Hook (PostToolUse):** run `pytest -q` in `PORTFOLIO/PLATFORM` after edits to `app/` so a broken checkout can't ship. `.claude/settings.json`.
- **Hook (PreToolUse):** block writes containing the owner's phone number or postal address to any repo file (public repo).
- **Skill `/outreach-day`** (user-only): Gmail check → send N from queue → top up with `tools/` scripts → log → commit. Keeps every daily run identical and cheaper.
- **Subagent `security-reviewer`:** for `app/main.py` checkout, webhook and sign-in code before any payment-flow change.
- **MCP:** Stripe (read-only) to see the first payment the moment it lands.

None of these were installed (the plugin is read-only); ask to set any of them up.
