"""Pick today's outreach rows in priority order and assign the A/B variant.

Usage: python3 -I tools/next_batch.py outreach_log.csv N
Prints CSV: row_index,company,email,draft,tier,variant

Tier 1 = inboxes read by HR/talent buyers, tier 2 = general inboxes,
tier 3 = job-applicant inboxes (careers@, jobs@ ...), sent last.
Variant alternates P (with the AI at Work price line) / N (without),
continuing from the variants already logged so the split stays even.
"""
import csv, re, sys

BUYER = re.compile(r"^(hr|h\.r|humanresources|human\.resources|human-resources|people|peopleops|people\.ops|"
                   r"peopleandculture|people-culture|culture|talent|talentacquisition|talent\.acquisition|ta|"
                   r"recruit|recruiting|recruitment|recruiter|recruiters|hiring|staffing|training|learning|ld|"
                   r"compliance|legal|operations|ops|coo|ceo|founders?|partners?|leadership|executive)$")
APPLICANT = re.compile(r"^(careers?|jobs?|employment|resumes?|cv|apply|applications?|applicants?|work|workwithus|joinus|join)$")
FREE = re.compile(r"@(gmail|yahoo|aol|icloud|hotmail|outlook|live|msn|me|ymail|comcast|att)\.")


def tier(email):
    local = email.split("@")[0].lower()
    if BUYER.match(local):
        return 1
    if APPLICANT.match(local):
        return 3
    return 2


def main(path, n):
    rows = list(csv.DictReader(open(path, newline="")))
    p = sum(1 for r in rows if "variant P" in r["status"])
    q = sum(1 for r in rows if "variant N" in r["status"])
    nxt = "P" if p <= q else "N"
    queued = [(i, r) for i, r in enumerate(rows)
              if r["status"] == "queued" and not FREE.search(r["email"].lower())]
    queued.sort(key=lambda x: (tier(x[1]["email"]), x[0]))
    w = csv.writer(sys.stdout)
    w.writerow(["row_index", "company", "email", "draft", "tier", "variant"])
    for i, r in queued[:n]:
        w.writerow([i, r["company"], r["email"], r["draft"], tier(r["email"]), nxt])
        nxt = "N" if nxt == "P" else "P"


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 100)
