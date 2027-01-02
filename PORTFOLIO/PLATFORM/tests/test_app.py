"""End-to-end tests of the platform: owner -> company -> admin -> learner -> certificate -> verify,
with two programs registered (the real AI governance program and a tiny demo program)."""
import json
import os
import re
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["OWNER_KEY"] = "owner-test"
os.environ["CERT_SIGNING_KEY"] = "test-only-key"
os.environ["DB_PATH"] = tempfile.mktemp(suffix=".db")
os.environ["PROGRAMS_FILE"] = str(ROOT / "tests" / "fixtures" / "programs.json")

from fastapi.testclient import TestClient  # noqa: E402
from app import certificates as cs  # noqa: E402
from app import main  # noqa: E402

AIG = main.PROGRAMS["ai-governance"]
DEMO = main.PROGRAMS["demo"]
QID = re.compile(r'name="([A-Z]+-[A-Z0-9]+-\d+)"')


def correct_form(html, P):
    return {qid: list(P.bank[qid]["correct"]) for qid in dict.fromkeys(QID.findall(html))}


def new_company(name, email, seats, program="ai-governance"):
    r = TestClient(main.app).post("/owner/companies", data={"key": "owner-test", "name": name, "admin_email": email,
                                                             "seats": seats, "program": program})
    admin = TestClient(main.app)
    admin.get(re.search(r"/login/[\w-]+", r.text).group(0))
    return r, admin


def learner_client(admin, name, program="ai-governance"):
    # Look the learner up in the database: splitting the admin page on a short name such as "Cy" could
    # match inside a random token on the page and pick up the wrong sign-in link.
    tok = main.db().execute("SELECT token FROM learners WHERE name=? ORDER BY id DESC LIMIT 1", (name,)).fetchone()[0]
    assert f"/login/{tok}" in admin.get(f"/admin?program={program}").text  # the admin sees this learner's link
    lr = TestClient(main.app)
    lr.get(f"/login/{tok}")
    return lr


def complete(lr, P):
    for m in P.modules:
        n = m["n"]
        html = lr.get(f"{P.base}/module/{n}/quiz").text
        action = re.search(rf'action="({P.base}/module/{n}/quiz/\d+)"', html).group(1)
        lr.post(action, data=correct_form(html, P))
    html = lr.get(f"{P.base}/final").text
    lr.post(re.search(rf"{P.base}/final/\d+", html).group(0), data=correct_form(html, P))


class Platform(unittest.TestCase):
    def test_full_journey(self):
        self.assertEqual(TestClient(main.app).post("/owner/companies", data={
            "key": "wrong", "name": "X", "admin_email": "a@x.com", "seats": 1}).status_code, 403)
        _, admin = new_company("Example Corp", "a@example.com", 1)
        admin.post("/admin/learners", data={"name": "Ada Example", "email": "ada@example.com", "program": AIG.slug})
        r = admin.post("/admin/learners", data={"name": "Bob", "email": "bob@example.com", "program": AIG.slug})
        self.assertEqual(r.status_code, 400)  # seat limit
        lr = learner_client(admin, "Ada Example")
        self.assertIn(AIG.title, lr.get("/learn", follow_redirects=True).text)  # one program: straight in
        self.assertIn(f"Pass all {AIG.n_modules} modules first", lr.get(f"{AIG.base}/final").text)
        for m in AIG.modules:
            n = m["n"]
            lesson = lr.get(f"{AIG.base}/module/{n}").text
            self.assertIn("Module %d quiz" % n, lesson)
            self.assertIn("Report an error", lesson)
            html = lr.get(f"{AIG.base}/module/{n}/quiz").text
            self.assertNotIn('"correct"', html)  # answers never sent to the browser
            self.assertLessEqual(len(set(QID.findall(html))), AIG.module_quiz_items)
            action = re.search(rf'action="({AIG.base}/module/\d/quiz/\d+)"', html).group(1)
            r = lr.post(action, data=correct_form(html, AIG))
            self.assertEqual(lr.post(action, data={}).status_code, 400)  # no resubmission
            self.assertIn("Module passed", r.text)
        html = lr.get(f"{AIG.base}/final").text
        attempt = re.search(rf"{AIG.base}/final/\d+", html).group(0)
        self.assertIn("Passed", lr.post(attempt, data=correct_form(html, AIG)).text)
        self.assertEqual(lr.post(attempt, data={}).status_code, 400)
        cert_page = lr.get(f"{AIG.base}/certificate").text
        cert_id = re.search(r"EC-AIG-\d{4}-[A-Z0-9]{6}", cert_page).group(0)
        self.assertIn("Ada Example", cert_page)
        self.assertIn("<svg", cert_page)  # QR code
        v = TestClient(main.app).get(f"/verify/{cert_id}").text
        self.assertIn("Valid", v)
        self.assertIn("Equality Consultation", v)
        self.assertIn("No certificate found", TestClient(main.app).get("/verify/EC-AIG-2026-NOPE00").text)
        self.assertIn(cert_id, admin.get("/admin/report.csv").text)
        self.assertIn("Completed", admin.get("/admin").text)
        report = admin.get(f"/admin/report?program={AIG.slug}").text
        self.assertIn(cert_id, report)
        self.assertIn("Ada Example", report)
        self.assertNotRegex(report.lower(), r"\bcertified\b")  # claims rule: completion, never "certified"
        self.assertIn(TestClient(main.app).get("/admin/report").status_code, (401, 403))  # admins only
        self.assertEqual(lr.get(f"{DEMO.base}").status_code, 403)  # not enrolled in the other program

    def test_two_programs(self):
        _, admin = new_company("Multi Co", "m@multi.co", 2)
        owner = TestClient(main.app)
        owner.post("/owner/login", data={"key": "owner-test"})
        cid = main.db().execute("SELECT id FROM companies WHERE admin_email='m@multi.co'").fetchone()[0]
        owner.post(f"/owner/companies/{cid}/programs", data={"program": "demo", "seats": 1})
        self.assertIn("DEM", owner.get("/owner").text)
        admin.post("/admin/learners", data={"name": "Mo Multi", "email": "mo@multi.co", "program": AIG.slug})
        admin.post("/admin/learners", data={"name": "Mo Multi", "email": "mo@multi.co", "program": DEMO.slug})
        r = admin.post("/admin/learners", data={"name": "No Seat", "email": "ns@multi.co", "program": DEMO.slug})
        self.assertEqual(r.status_code, 400)  # demo has 1 seat
        self.assertIn("Demo Program", admin.get("/admin?program=demo").text)
        con = main.db()
        self.assertEqual(con.execute("SELECT COUNT(*) FROM learners WHERE email='mo@multi.co'").fetchone()[0], 1)
        lr = learner_client(admin, "Mo Multi", "demo")
        home = lr.get("/learn").text  # two programs: picker
        self.assertIn(AIG.title, home)
        self.assertIn(DEMO.title, home)
        self.assertIn('href="/files/demo/x.csv"', lr.get(f"{DEMO.base}/module/1").text)
        complete(lr, DEMO)
        cert_page = lr.get(f"{DEMO.base}/certificate").text
        self.assertRegex(cert_page, r"EC-DEM-\d{4}-[A-Z0-9]{6}")
        self.assertIn("Not yet", lr.get(f"{AIG.base}/certificate").text)  # progress is per program
        report = admin.get("/admin/report.csv").text
        self.assertIn("Demo Program", report)
        self.assertIn(AIG.title, report)
        self.assertEqual(owner.post(f"/owner/companies/{cid}/programs",
                                    data={"program": "demo", "seats": 0}).status_code, 400)

    def test_tampered_certificate_hides_details(self):
        _, admin = new_company("Tamper Co", "t@tamper.co", 1, program="demo")
        admin.post("/admin/learners", data={"name": "Tia Tamper", "email": "tia@tamper.co", "program": DEMO.slug})
        lr = learner_client(admin, "Tia Tamper", "demo")
        complete(lr, DEMO)
        cid = re.search(r"EC-DEM-\d{4}-[A-Z0-9]{6}", lr.get(f"{DEMO.base}/certificate").text).group(0)
        con = main.db()
        payload = con.execute("SELECT payload FROM certificates WHERE cert_id=?", (cid,)).fetchone()[0]
        con.execute("UPDATE certificates SET payload=? WHERE cert_id=?", (payload.replace("Tia Tamper", "Forged Name"), cid))
        con.commit()
        page = TestClient(main.app).get(f"/verify/{cid}").text
        self.assertIn("Not valid", page)
        self.assertNotIn("Forged Name", page)  # an altered record must not render as a certificate

    def test_public_pages(self):
        c = TestClient(main.app)
        for path in ("/", "/ai-governance", "/demo", "/verify", "/signin", "/owner", "/static/app.css",
                     "/static/app.js", "/healthz", "/files/ai-governance/ai-inventory.csv"):
            self.assertEqual(c.get(path).status_code, 200, path)
        self.assertEqual(c.get("/nope").status_code, 404)
        home = c.get("/").text
        self.assertIn('href="/ai-governance"', home)
        self.assertIn('href="/demo"', home)
        self.assertIn("Equality Consultation", home)

    def test_course_page_for_buyers(self):
        c = TestClient(main.app)
        for slug in ("ai-governance", "demo"):
            page = c.get(f"/{slug}").text
            for word in ("Pilot", "-draft", "PILOT"):
                self.assertNotIn(word, page, f"{slug} shows a draft label")
            self.assertIn("Certificate of Completion", page)
            self.assertIn(f"About {main.PROGRAMS[slug].total_hours} hours", page)
            self.assertNotIn('class="cite"', page.split('id="curriculum"')[1].split("</section>")[0])
        page = c.get("/ai-governance").text
        for text in ("$495", "$445", "$395", "$595", "50 or more seats", "subject=Free%20seat", "Who should take it",
                     "Why now", "What is your refund policy?", "What data do you keep"):
            self.assertIn(text, page)
        self.assertNotIn("subject=Free%20seat", c.get("/demo").text)  # no free-seat offer on a coming-soon course

    def test_bulk_add(self):
        _, admin = new_company("Z", "z@z.com", 3)
        r = admin.post("/admin/learners/bulk", data={"program": AIG.slug, "lines":
                       "Ann One, ann@z.com\nBad line\nBen Two <ben@z.com>\nAnn Dup, ann@z.com\nCal Three, cal@z.com\nDee Four, dee@z.com"})
        self.assertIn("Added 3 learners", r.text)
        self.assertIn("Skipped 3", r.text)
        self.assertIn("Ben Two", r.text)

    def test_wrong_answers_fail(self):
        _, admin = new_company("Y", "y@y.com", 2)
        admin.post("/admin/learners", data={"name": "Cy", "email": "cy@y.com", "program": AIG.slug})
        lr = learner_client(admin, "Cy")
        action = re.search(rf'action="({AIG.base}/module/1/quiz/\d+)"', lr.get(f"{AIG.base}/module/1/quiz").text).group(1)
        self.assertIn("Not passed yet", lr.post(action, data={}).text)
        self.assertIn("Not yet", lr.get(f"{AIG.base}/certificate").text)

    def test_email_signin_and_invites(self):
        _, admin = new_company("Mail Co", "boss@mail.co", 3)
        admin.post("/admin/learners", data={"name": "Eve Mail", "email": "eve@mail.co", "program": AIG.slug})
        con = main.db()
        count = lambda to, kind: con.execute("SELECT COUNT(*) FROM outbox WHERE to_email=? AND kind=?", (to, kind)).fetchone()[0]
        self.assertEqual(count("eve@mail.co", "invite"), 1)
        self.assertEqual(count("boss@mail.co", "admin_invite"), 1)
        subject = con.execute("SELECT subject FROM outbox WHERE to_email='eve@mail.co'").fetchone()[0]
        self.assertIn(AIG.title, subject)
        lid = con.execute("SELECT id FROM learners WHERE email='eve@mail.co'").fetchone()[0]
        admin.post(f"/admin/learners/{lid}/invite", data={"program": AIG.slug})
        self.assertEqual(count("eve@mail.co", "invite"), 2)
        u = TestClient(main.app)
        self.assertIn("Check your email", u.post("/signin", data={"email": "nobody@nowhere.co"}).text)
        self.assertIn("Check your email", u.post("/signin", data={"email": "EVE@mail.co"}).text)
        tok = con.execute("SELECT token FROM login_links WHERE email='eve@mail.co' ORDER BY created_at DESC").fetchone()[0]
        self.assertEqual(con.execute("SELECT COUNT(*) FROM outbox WHERE to_email='nobody@nowhere.co'").fetchone()[0], 0)
        self.assertIn("Eve Mail", u.get(f"/signin/{tok}").text)
        self.assertEqual(TestClient(main.app).get(f"/signin/{tok}").status_code, 400)  # one-time
        for _ in range(4):
            u.post("/signin", data={"email": "eve@mail.co"})
        self.assertEqual(count("eve@mail.co", "signin"), 3)

    def test_mailer_provider(self):
        from unittest import mock
        from app import mailer
        with mock.patch.dict(os.environ, {"EMAIL_PROVIDER": "resend", "EMAIL_API_KEY": "k", "EMAIL_FROM": "A <a@x.co>"}), \
                mock.patch.object(mailer, "_post", return_value={"id": "abc"}) as post:
            self.assertEqual(mailer.send(main.db, "t@x.co", "test", "S", "<p>h</p>", "h"), "sent")
            self.assertEqual(post.call_args[0][0], "https://api.resend.com/emails")
        self.assertEqual(mailer.send(main.db, "t@x.co", "test", "S", "<p>h</p>", "h"), "logged")


GATES = dict(final_score=0.8, modules_passed=8, identity_confirmed=True, seat_active=True)
SPEC = dict(code="AIG", title="Running AI Governance", version="1.0", issued_on="2027-03-01", min_score=0.75,
            modules_required=8)


class Certificates(unittest.TestCase):
    def test_issue_and_verify(self):
        c = cs.issue("Ada Example", **SPEC, **GATES)
        self.assertTrue(c.cert_id.startswith("EC-AIG-2027-"))
        self.assertEqual(cs.verify(c), (True, "valid"))
        self.assertIn("not a professional certification", c.statement)

    def test_tamper_detected(self):
        c = cs.issue("Ada Example", **SPEC, **GATES)
        self.assertFalse(cs.verify(replace(c, learner_name="Mallory"))[0])

    def test_ineligible_blocked(self):
        with self.assertRaises(cs.IneligibleError):
            cs.issue("Ada", **SPEC, **{**GATES, "modules_passed": 7})
        with self.assertRaises(cs.IneligibleError):
            cs.issue("Ada", **SPEC, **{**GATES, "final_score": 0.5})

    def test_extra_statement_and_revocation(self):
        c = cs.issue("Ada", **SPEC, extra_statement="Not affiliated with X.", **GATES)
        self.assertIn("Not affiliated with X.", c.statement)
        self.assertEqual(cs.verify(c, revoked={c.cert_id}), (False, "revoked"))


class Legal(unittest.TestCase):
    def test_legal_pages(self):
        c = TestClient(main.app)
        for name in main.LEGAL_PAGES:
            r = c.get(f"/legal/{name}")
            self.assertEqual(r.status_code, 200)
            self.assertIn("Draft.", r.text)
        self.assertEqual(c.get("/legal/nope").status_code, 404)


if __name__ == "__main__":
    unittest.main()


class ExamStep(unittest.TestCase):
    def test_voucher_flow(self):
        owner = TestClient(main.app)
        owner.post("/owner/login", data={"key": "owner-test"})
        _, admin = new_company("Ex Co", "x@exco.com", 2, program="demo")
        admin.post("/admin/learners", data={"name": "Eva Exam", "email": "eva@exco.com", "program": DEMO.slug})
        admin.post("/admin/learners", data={"name": "Ned Next", "email": "ned@exco.com", "program": DEMO.slug})
        lr = learner_client(admin, "Eva Exam", "demo")
        # Not finished yet: no exam step
        lr.post(f"{DEMO.base}/exam")
        self.assertIsNone(main.db().execute("SELECT 1 FROM exam_vouchers WHERE code='V-1'").fetchone())
        self.assertEqual(owner.post("/owner/exams/vouchers", data={"program": "demo", "codes": "V-1\nV-1\n"}).status_code, 200)
        complete(lr, DEMO)
        self.assertIn("TestBoard", lr.get(f"{DEMO.base}/certificate").text)
        lr.post(f"{DEMO.base}/exam")
        lr.post(f"{DEMO.base}/exam")  # a second click must not take a second voucher
        page = lr.get(f"{DEMO.base}/exam").text
        self.assertIn("V-1", page)
        self.assertIn("independently", page)
        # Second learner: the only voucher is gone, so they are queued and the owner is told
        ned = learner_client(admin, "Ned Next", "demo")
        complete(ned, DEMO)
        ned.post(f"{DEMO.base}/exam")
        con = main.db()
        nid = con.execute("SELECT id FROM learners WHERE email='ned@exco.com'").fetchone()[0]
        self.assertEqual(main.exam_status(con, nid, "demo")["status"], "requested")
        self.assertNotIn("V-1", ned.get(f"{DEMO.base}/exam").text)
        self.assertIn("Ned Next", owner.get("/owner/exams").text)
        owner.post("/owner/exams/status", data={"learner_id": nid, "program": "demo", "status": "passed"})
        self.assertEqual(main.exam_status(main.db(), nid, "demo")["status"], "passed")
        self.assertEqual(owner.post("/owner/exams/status", data={"learner_id": nid, "program": "demo",
                                                                 "status": "bogus"}).status_code, 400)
        self.assertIn(main.EXAM_STATUSES["passed"], admin.get("/admin/report.csv").text)

    def test_no_exam_program(self):
        _, admin = new_company("NoEx", "n@noex.com", 1)
        admin.post("/admin/learners", data={"name": "Nia Noex", "email": "nia@noex.com", "program": AIG.slug})
        lr = learner_client(admin, "Nia Noex")
        self.assertEqual(lr.get(f"{AIG.base}/exam").status_code, 404)
        anon = TestClient(main.app)
        self.assertNotIn("External exams", anon.get("/owner/exams").text)  # owner only


class Checkout(unittest.TestCase):
    def setUp(self):
        os.environ.update(STRIPE_SECRET_KEY="sk_test_x", STRIPE_WEBHOOK_SECRET="whsec_test", WAITLIST_ON="1")
        self.calls = []

        def fake_stripe(path, data):
            self.calls.append((path, data))
            return {"id": f"cs_test_{data['client_reference_id']}", "url": "https://checkout.stripe.com/pay/x"}
        self._orig, main.stripe_api = main.stripe_api, fake_stripe
        self._status, DEMO.status = DEMO.status, "draft"  # coming-soon programs can't be bought

    def tearDown(self):
        main.stripe_api = self._orig
        DEMO.status = self._status
        for k in ("STRIPE_SECRET_KEY", "STRIPE_WEBHOOK_SECRET", "WAITLIST_ON"):
            os.environ.pop(k, None)

    def hook(self, c, event, secret="whsec_test", ts=None):
        import hashlib, hmac, json, time
        body = json.dumps(event).encode()
        ts = str(ts or int(time.time()))
        sig = hmac.new(secret.encode(), ts.encode() + b"." + body, hashlib.sha256).hexdigest()
        return c.post("/stripe/webhook", content=body, headers={"stripe-signature": f"t={ts},v1={sig}"})

    def test_link_tag_follows_visitor_to_order(self):
        c = TestClient(main.app)
        page = c.get("/demo?src=email-p").text
        self.assertIn('/demo/buy?src=email-p"', page)  # buy links carry the email tag
        self.assertIn('/demo/buy"', c.get("/demo").text)  # no tag, plain link
        buy = c.get("/demo/buy?src=Email-P<x>").text
        self.assertIn('name="src" value="email-px"', buy)  # sanitised
        r = c.post("/demo/buy", data={"company": "Tagco", "admin_email": "a@tagco.com", "seats": 3,
                                       "terms": "yes", "src": "email-p"}, follow_redirects=False)
        self.assertIn(r.status_code, (302, 303))
        row = main.db().execute("SELECT src FROM orders WHERE company='Tagco'").fetchone()
        self.assertEqual(row["src"], "email-p")
        self.assertTrue(self.calls[-1][1]["cancel_url"].endswith("/demo/buy?src=email-p"))
        report = c.post("/owner/visits", data={"key": os.environ["OWNER_KEY"]}).text
        self.assertIn("email-p", report.split("Orders by source")[1])

    def test_min_order_and_paid_webhook_creates_company(self):
        self.assertEqual(DEMO.min_seats, 3)  # $250 minimum at $100 a seat
        c = TestClient(main.app)
        self.assertIn('/demo/buy"', c.get("/demo").text)
        main.PROGRAMS["ai-governance"] = replace(AIG, checkout={})  # a program with no online price
        try:
            self.assertEqual(c.get("/ai-governance/buy").status_code, 404)
        finally:
            main.PROGRAMS["ai-governance"] = AIG
        if AIG.status != "coming-soon":  # the real AI program shows its volume tiers
            buy = c.get("/ai-governance/buy").text
            self.assertIn("$595 per seat, $495 from 5 seats, $445 from 10 seats, $395 from 25 seats", buy)
            self.assertIn("buy as few as 1 seat", buy)
        form = {"company": "Paycorp", "admin_email": "boss@paycorp.com", "seats": 2, "terms": "yes"}
        self.assertEqual(c.post("/demo/buy", data=form).status_code, 400)
        self.assertEqual(c.post("/demo/buy", data=dict(form, seats=3, terms="")).status_code, 400)
        r = c.post("/demo/buy", data=dict(form, seats=3), follow_redirects=False)
        self.assertEqual(r.headers["location"], "https://checkout.stripe.com/pay/x")
        self.assertEqual(self.calls[0][1]["line_items[0][quantity]"], "3")
        oid = main.db().execute("SELECT id FROM orders WHERE company='Paycorp'").fetchone()[0]
        sid = f"cs_test_{oid}"
        self.assertIn("confirming", c.get(f"/buy/done?order={oid}").text)
        ev = {"type": "checkout.session.completed",
              "data": {"object": {"id": sid, "payment_status": "paid", "amount_subtotal": 30000}}}
        self.assertEqual(self.hook(c, ev, secret="wrong").status_code, 400)
        self.assertEqual(self.hook(c, ev, ts=1).status_code, 400)  # too old
        self.assertEqual(self.hook(c, ev).status_code, 200)
        self.assertEqual(self.hook(c, ev).status_code, 200)  # Stripe retries: still one company
        con = main.db()
        self.assertEqual(con.execute("SELECT COUNT(*) FROM companies WHERE admin_email='boss@paycorp.com'").fetchone()[0], 1)
        self.assertEqual(con.execute("SELECT seats FROM company_programs cp JOIN companies c ON c.id=cp.company_id "
                                     "WHERE c.admin_email='boss@paycorp.com'").fetchone()[0], 3)
        self.assertIn("Thank you", c.get(f"/buy/done?order={oid}").text)

    def test_wrong_amount_is_held(self):
        c = TestClient(main.app)
        c.post("/demo/buy", data={"company": "Cheat", "admin_email": "c@cheat.com", "seats": 3, "terms": "yes"})
        oid = main.db().execute("SELECT id FROM orders WHERE company='Cheat'").fetchone()[0]
        ev = {"type": "checkout.session.completed",
              "data": {"object": {"id": f"cs_test_{oid}", "payment_status": "paid", "amount_subtotal": 100}}}
        self.hook(c, ev)
        self.assertIsNone(main.db().execute("SELECT 1 FROM companies WHERE admin_email='c@cheat.com'").fetchone())

    def test_waitlist(self):
        c = TestClient(main.app)
        self.assertIn('id="waitlist"', c.get("/demo").text)  # demo is not live yet
        os.environ["WAITLIST_ON"] = "0"
        self.assertEqual(c.post("/demo/waitlist", data={"email": "a@b.co", "consent": "yes"}).status_code, 404)
        os.environ["WAITLIST_ON"] = "1"
        self.assertEqual(c.post("/demo/waitlist", data={"email": "a@b.co"}).status_code, 400)  # no consent
        c.post("/demo/waitlist", data={"email": "Wa@List.co", "consent": "yes", "seats": "12"})
        c.post("/demo/waitlist", data={"email": "bot@x.co", "consent": "yes", "website": "spam"})
        owner = TestClient(main.app)
        owner.post("/owner/login", data={"key": "owner-test"})
        csv_text = owner.get("/owner/waitlist.csv").text
        self.assertIn("wa@list.co", csv_text)
        self.assertNotIn("bot@x.co", csv_text)
        self.assertIn("12 seats", owner.get("/owner/orders").text)
        leave = re.search(r"https?://\S+/waitlist/leave\?\S+", csv_text).group(0).replace("http://localhost:8000", "")
        self.assertEqual(c.get(leave.replace("s=", "s=0")).status_code, 400)
        self.assertEqual(c.get(leave).status_code, 200)
        self.assertNotIn("wa@list.co", owner.get("/owner/waitlist.csv").text)


class ReviewSeat(unittest.TestCase):
    def test_create_sends_no_email_and_signs_in(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import demo_seat
        con = main.db()
        before = con.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
        r = demo_seat.create(SimpleNamespace(company="Prospect Co", admin_email="it@prospect.example",
                                             learner=["Pat Prospect <pat@prospect.example>"],
                                             program="ai-governance", seats=1))
        self.assertEqual(r["company"], "Prospect Co (review)")
        self.assertEqual(main.db().execute("SELECT COUNT(*) FROM outbox").fetchone()[0], before)
        lr = TestClient(main.app)
        lr.get(r["learners"][0]["link"].split(main.base_url())[1])
        self.assertIn(AIG.title, lr.get("/learn", follow_redirects=True).text)
        with self.assertRaises(SystemExit):  # same company twice
            demo_seat.create(SimpleNamespace(company="Prospect Co", admin_email="x@prospect.example", learner=None,
                                             program="ai-governance", seats=1))


class Tiers(unittest.TestCase):
    def test_volume_tiers(self):
        P = replace(DEMO, checkout={"seat_price_usd": 495, "min_seats": 5, "tiers": [[25, 395], [10, 445]],
                                    "max_online_seats": 49})
        self.assertEqual([P.price_for(n) for n in (5, 9, 10, 24, 25, 49)], [495, 495, 445, 445, 395, 395])
        self.assertEqual(P.tiers, [(1, 495), (10, 445), (25, 395)])
        self.assertEqual((P.min_seats, P.max_online_seats), (5, 49))
        self.assertEqual(replace(DEMO, checkout={}).tiers, [])


class PracticeAndAnalytics(unittest.TestCase):
    def test_practice_weak_areas_and_timed_simulation(self):
        _, admin = new_company("Practice Co", "it@practice.example", 2)
        admin.post("/admin/learners", data={"program": "ai-governance", "name": "Pat Practice", "email": "pat@practice.example"})
        lr = learner_client(admin, "Pat Practice")
        P = AIG
        # a wrong module-1 quiz creates weak areas; it never counts as a pass
        html = lr.get(f"{P.base}/module/1/quiz").text
        action = re.search(rf'action="({P.base}/module/1/quiz/\d+)"', html).group(1)
        lr.post(action, data={})
        prog_page = lr.get(f"{P.base}/progress").text
        self.assertIn("Weak", prog_page)
        self.assertIn("Re-read Module 1", prog_page)
        # practise the weak areas: items all come from module 1
        html = lr.post(f"{P.base}/practice", data={"mode": "weak", "size": "10"}).text
        ids = set(QID.findall(html))
        self.assertTrue(ids and all(P.bank[i]["objective"].startswith("LO1.") for i in ids))
        action = re.search(rf'action="({P.base}/practice/\d+)"', html).group(1)
        res = lr.post(action, data=correct_form(html, P)).text
        self.assertIn("did not count towards your certificate", res)
        self.assertIn("not a prediction", res)
        self.assertEqual(lr.post(action, data={}).status_code, 400)  # no double submit
        # practice never passes a module
        lid = main.db().execute("SELECT id FROM learners WHERE email='pat@practice.example'").fetchone()[0]
        self.assertEqual(main.learner_status(main.db(), lid, P.slug)[0], set())
        # timed simulation: final-length set with a deadline and a visible timer
        html = lr.post(f"{P.base}/practice", data={"mode": "timed"}).text
        self.assertEqual(len(set(QID.findall(html))), P.final_items)
        self.assertIn("data-deadline=", html)
        self.assertIn("data-timer", html)
        # module-only practice
        html = lr.post(f"{P.base}/practice", data={"mode": "practice", "module": "3", "size": "20"}).text
        self.assertTrue(all(P.bank[i]["objective"].startswith("LO3.") for i in set(QID.findall(html))))
        # strangers can't see someone's progress
        self.assertIn(TestClient(main.app).get(f"{P.base}/progress", follow_redirects=False).status_code, (303, 401, 403))

    def test_glossary_public_and_in_course(self):
        pub = TestClient(main.app).get("/ai-governance/glossary")
        self.assertEqual(pub.status_code, 200)
        self.assertIn("Deployer", pub.text)
        self.assertIn("Art. 3(4)", pub.text)
        self.assertNotIn("certified", pub.text.lower())
        self.assertEqual(TestClient(main.app).get("/demo/glossary").status_code, 404)  # no glossary file
        for t in AIG.glossary:
            self.assertTrue(t["definition"] and t["ref_id"] and t["pinpoint"] and t["module"] in AIG.mod, t["term"])


class Diagnostic(unittest.TestCase):
    def test_public_diagnostic_is_stateless_and_reserved(self):
        c = TestClient(main.app)
        html = c.get("/ai-governance/diagnostic").text
        ids = list(dict.fromkeys(QID.findall(html)))
        self.assertEqual(sorted(ids), sorted(AIG.diagnostic))
        self.assertEqual(len({AIG.bank[i]["objective"].split(".")[0] for i in ids}), AIG.n_modules)  # every module
        before = main.db().execute("SELECT COUNT(*) FROM item_responses").fetchone()[0]
        res = c.post("/ai-governance/diagnostic", data={"ids": ",".join(ids), **correct_form(html, AIG)}).text
        self.assertIn(f"{len(ids)} of {len(ids)} correct", res)
        self.assertIn("does not predict", res)
        self.assertEqual(main.db().execute("SELECT COUNT(*) FROM item_responses").fetchone()[0], before)  # nothing stored
        # reserved items never appear in quizzes, practice pools or the final
        for m in AIG.modules:
            self.assertFalse({q["id"] for q in AIG.module_items(m["n"])} & set(AIG.diagnostic))
        for _ in range(20):
            self.assertFalse(set(AIG.draw_final()) & set(AIG.diagnostic))
        self.assertEqual(c.get("/demo/diagnostic").status_code, 404)
        # tampered ids fall back to the reserved set rather than exposing other bank items
        res = c.post("/ai-governance/diagnostic", data={"ids": "GAA-P1-200"}).text
        self.assertNotIn("GAA-P1-200", res)


class Reminders(unittest.TestCase):
    def test_nudges_and_digest_are_idempotent(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import reminders
        from datetime import datetime, timedelta, timezone
        _, admin = new_company("Nudge Co", "it@nudge.example", 3)
        admin.post("/admin/learners", data={"program": "ai-governance", "name": "Nia Nudge", "email": "nia@nudge.example"})
        con = main.db()
        lid = con.execute("SELECT id FROM learners WHERE email='nia@nudge.example'").fetchone()[0]
        later = datetime.now(timezone.utc) + timedelta(days=8)
        mine = lambda due: [r for r in due if r["to"] in ("nia@nudge.example", "it@nudge.example")]
        self.assertEqual({r["kind"] for r in mine(reminders.plan(main, datetime.now(timezone.utc)))}, {"admin_digest"})
        due = mine(reminders.run(send=True, today=later))
        self.assertEqual(sorted(r["kind"] for r in due), ["admin_digest", "nudge_start"])
        self.assertIn("/login/", due[1]["ctx"]["link"] if due[1]["kind"] == "nudge_start" else due[0]["ctx"]["link"])
        self.assertEqual(mine(reminders.plan(main, later)), [])  # nothing twice
        logged = con.execute("SELECT COUNT(*) FROM outbox WHERE to_email='nia@nudge.example' AND kind='nudge_start'").fetchone()[0]
        self.assertEqual(logged, 1)
        # once signed in and idle for 3 weeks: a "continue" nudge; finished learners get nothing
        con.execute("UPDATE learners SET first_login_at=? WHERE id=?", ("2026-01-01T00:00:00+00:00", lid))
        con.commit()
        self.assertEqual([r["kind"] for r in mine(reminders.plan(main, later))], ["nudge_continue"])


class SalesTools(unittest.TestCase):
    def test_quote_policy(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import quote
        from datetime import date
        q = quote.build_quote(AIG, "Acme", "Head of Privacy", 12, date(2026, 12, 4))
        self.assertEqual((q["unit"], q["total"], q["needs_approval"]), (445, 5340, False))
        html = quote.render(q)
        self.assertIn("$5,340", html)
        self.assertNotIn("OWNER APPROVAL NEEDED", html)
        self.assertNotIn("certified", html.lower())
        d = quote.build_quote(AIG, "Acme", "", 12, date(2026, 12, 4), discount_pct=10)
        self.assertTrue(d["needs_approval"])
        self.assertIn("OWNER APPROVAL NEEDED", quote.render(d))
        self.assertFalse(quote.build_quote(AIG, "Acme", "", 12, date(2026, 12, 4), discount_pct=10,
                                           owner_approved=True)["needs_approval"])
        with self.assertRaises(ValueError):
            quote.build_quote(AIG, "Acme", "", 0, date(2026, 12, 4))  # below the minimum
        with self.assertRaises(ValueError):
            quote.build_quote(AIG, "Acme", "", 60, date(2026, 12, 4))  # 50+ needs the owner's price
        self.assertTrue(quote.build_quote(AIG, "Acme", "", 60, date(2026, 12, 4), unit_price=350)["needs_approval"])

    def test_acquisition_dashboard(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import acquisition_dashboard as ad
        m = ad.metrics(ROOT.parent / "01_DPCERT_RESPONSIBLE_AI")
        k = dict(m["kpis"])
        self.assertGreater(k["Leads discovered"], 0)
        self.assertIsNone(k["Customer lifetime value"])  # never estimated
        if not k["Outreach sent"]:
            self.assertIsNone(k["Response rate"])
        self.assertEqual(m["funnel"][0][1], len(m["accounts"]))
        self.assertIn("Customer acquisition dashboard", ad.render(m))


class HelpCentre(unittest.TestCase):
    def test_help_page(self):
        r = TestClient(main.app).get("/help")
        self.assertEqual(r.status_code, 200)
        self.assertIn("14 days", r.text)
        self.assertIn("never decided automatically", r.text)
        self.assertNotIn("accredited certification", r.text.lower().replace("not a professional certification or accreditation", ""))


class Tutor(unittest.TestCase):
    def test_off_by_default_and_grounded_when_on(self):
        from app import tutor
        _, admin = new_company("Tutor Co", "it@tutor.example", 2)
        admin.post("/admin/learners", data={"program": "ai-governance", "name": "Tia Tutor", "email": "tia@tutor.example"})
        lr = learner_client(admin, "Tia Tutor")
        self.assertEqual(lr.get(f"{AIG.base}/ask").status_code, 404)  # off by default
        hits = tutor.retrieve(AIG, "When does a deployer become a provider?")
        self.assertTrue(hits and any("Module 2" in h["title"] or "Glossary" in h["title"] for h in hits))
        seen = {}

        class Fake:
            class beta:
                class messages:
                    @staticmethod
                    def create(**kw):
                        seen.update(kw)
                        body = '{"covered": true, "parts": [{"kind": "official", "text": "A deployer that puts its name on a high-risk system becomes a provider.", "source": "Art. 25(1)(a)"}, {"kind": "made_up", "text": "x", "source": ""}], "modules": [2, 99]}'
                        return SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text=body)])

        os.environ["TUTOR_ON"] = "1"
        main.TUTOR_CLIENT = Fake()
        try:
            page = lr.post(f"{AIG.base}/ask", data={"question": "When does a deployer become a provider?"}).text
        finally:
            os.environ.pop("TUTOR_ON")
            main.TUTOR_CLIENT = None
        self.assertIn("Official requirement", page)
        self.assertIn("Art. 25(1)(a)", page)
        self.assertNotIn("made_up", page)  # unknown labels dropped
        self.assertIn("Module 2:", page)
        self.assertIn("<excerpt", seen["messages"][0]["content"])  # answers are grounded in course excerpts
        self.assertEqual(seen["output_config"]["format"]["type"], "json_schema")
        logged = main.db().execute("SELECT status FROM tutor_log ORDER BY id DESC LIMIT 1").fetchone()[0]
        self.assertEqual(logged, "ok")


class AccessPeriod(unittest.TestCase):
    def test_access_ends_but_certificate_stays(self):
        self.assertEqual(AIG.access_days, 365)
        _, admin = new_company("Expiry Co", "it@expiry.example", 2)
        admin.post("/admin/learners", data={"program": "ai-governance", "name": "Eve Expiry", "email": "eve@expiry.example"})
        lr = learner_client(admin, "Eve Expiry")
        complete(lr, AIG)
        self.assertEqual(lr.get(f"{AIG.base}/certificate").status_code, 200)
        con = main.db()
        lid = con.execute("SELECT id FROM learners WHERE email='eve@expiry.example'").fetchone()[0]
        con.execute("UPDATE enrollments SET created_at='2025-01-01T00:00:00+00:00' WHERE learner_id=?", (lid,))
        con.commit()
        r = lr.get(f"{AIG.base}/module/1")
        self.assertEqual(r.status_code, 403)
        self.assertIn("stays valid", r.text)
        self.assertEqual(lr.get(f"{AIG.base}/certificate").status_code, 200)


class StudyGuide(unittest.TestCase):
    def test_guide_built_from_lessons(self):
        g = main.study_guide(AIG)
        self.assertEqual(len(g), AIG.n_modules)
        self.assertTrue(all(x["objectives"] and x["sections"] for x in g))
        self.assertTrue(any(x["key_ideas"] for x in g))
        _, admin = new_company("Guide Co", "it@guide.example", 1)
        admin.post("/admin/learners", data={"program": "ai-governance", "name": "Gus Guide", "email": "gus@guide.example"})
        page = learner_client(admin, "Gus Guide").get(f"{AIG.base}/study-guide").text
        self.assertIn("Key ideas", page)
        self.assertIn("Module 8:", page)


class SourceWatch(unittest.TestCase):
    def test_detects_change_and_failure_without_editing_content(self):
        import shutil
        sys.path.insert(0, str(ROOT / "tools"))
        import source_watch as sw
        biz = Path(tempfile.mkdtemp()) / "biz"
        shutil.copytree(ROOT.parent / "01_DPCERT_RESPONSIBLE_AI" / "data", biz / "data")
        (biz / "data" / "source_watch.json").unlink(missing_ok=True)
        bank_before = (biz / "data" / "question_bank.json").read_text()
        pages = {}

        def fetcher(url):
            if "nyc" in url:
                raise OSError("blocked")
            return pages.get(url, "<html><body>Article 4 text v1</body></html>")

        first = sw.run(biz, fetcher=fetcher, today="2026-12-04")
        self.assertTrue(first["new"] and not first["changed"])
        self.assertTrue(all(not x["ref"]["url"].startswith("http") for x in first["no_url"]))  # placeholders listed, not fetched
        refs = json.loads((biz / "data" / "reference_library.json").read_text())
        eu = next(r for r in refs if r["ref_id"] == "R-EU-AIA")["url"]
        pages[eu] = "<html><body><script>x()</script>Article 4 text v2</body></html>"
        second = sw.run(biz, fetcher=fetcher, today="2026-12-05")
        self.assertEqual([c["ref"]["ref_id"] for c in second["changed"]], ["R-EU-AIA"])
        self.assertIn("questions", second["report"])
        self.assertIn("AI literacy", second["report"])  # glossary terms that cite the changed source
        self.assertTrue(any("nyc" in f["ref"]["url"] for f in second["failed"]) or not any("nyc" in (r.get("url") or "") for r in refs))
        self.assertEqual(len(sw.run(biz, fetcher=fetcher, today="2026-12-05")["changed"]), 1)  # still flagged until accepted
        sw.run(biz, accept=True, fetcher=fetcher, today="2026-12-06")
        self.assertEqual(sw.run(biz, fetcher=fetcher)["changed"], [])
        self.assertEqual((biz / "data" / "question_bank.json").read_text(), bank_before)  # never edits content
