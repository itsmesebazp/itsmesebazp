"""Lesson content for P1 AI Governance Practitioner (v1.0-draft).

Original text. Each rule carries its article or clause. `<span class="verify">` marks
statements resting on secondary sources (see 21_SOURCE_REGISTER.md).
"""

def c(t):
    return f'<span class="cite">{t}</span>'


V = '<span class="verify">verify</span>'

MODULES = [
 dict(n=1, minutes=45, title="The AI governance landscape", html=f"""
<p>Three kinds of rules shape AI governance, and they behave differently.</p>
<ul>
<li><b>Binding law</b> creates legal duties and penalties: the EU AI Act {c("Reg. (EU) 2024/1689")}, the GDPR {c("Reg. (EU) 2016/679")}, Colorado's AI law {c("SB 26-189")} and New York City's hiring-tool law {c("Local Law 144")}.</li>
<li><b>Voluntary frameworks</b> describe good practice but carry no penalties: the NIST AI Risk Management Framework {c("NIST AI 100-1")} and the OECD AI Principles.</li>
<li><b>Certifiable standards</b> let an independent certification body audit your management system: ISO/IEC 42001 {c("ISO/IEC 42001:2023")}. ISO writes the standard but does not certify anyone.</li>
</ul>
<h2>The EU AI Act's risk-based structure</h2>
<p>The AI Act regulates <i>uses</i> of AI by risk level:</p>
<div class="tablewrap"><table>
<tr><th>Tier</th><th>What it means</th><th>Where</th></tr>
<tr><td>Prohibited</td><td>Banned uses, such as social scoring or emotion recognition at work</td><td>{c("Art. 5")}</td></tr>
<tr><td>High-risk</td><td>Allowed with strict duties: risk management, data governance, human oversight, logging</td><td>{c("Art. 6")} {c("Annex III")}</td></tr>
<tr><td>Transparency</td><td>People must be told, for example when they talk to a chatbot or see a deepfake</td><td>{c("Art. 50")}</td></tr>
<tr><td>Minimal</td><td>Everything else; no specific duties beyond AI literacy</td><td>{c("Art. 4")}</td></tr>
</table></div>
<h2>Key dates</h2>
<p>The Act entered into force on 1 August 2024. The prohibitions and the AI literacy provision applied from 2 February 2025 {c("Art. 113(a)")}. In 2026 the "Digital Omnibus on AI" amended the Act, and those amendments entered into force on 27 July 2026 {V}. Always take the remaining application dates from the current consolidated text on EUR-Lex, because they have changed.</p>
<div class="box scenario"><h3>Workplace scenario</h3><p>Your CEO asks: "Are we ISO 42001 certified, so we're AI Act compliant?" The answer is no. ISO/IEC 42001 certification shows you run a management system. It does not by itself prove you meet each legal duty in the AI Act. Use the standard to organise your work, and map each legal duty separately.</p></div>
"""),
 dict(n=2, minutes=50, title="Roles and scope", html=f"""
<p>Your duties under the AI Act depend on your <b>role</b> for each AI system. One company can hold different roles for different systems.</p>
<div class="tablewrap"><table>
<tr><th>Role</th><th>Plain meaning</th><th>Where</th></tr>
<tr><td>Provider</td><td>Develops the system (or has it developed) and puts it on the market or into service under its own name</td><td>{c("Art. 3(3)")}</td></tr>
<tr><td>Deployer</td><td>Uses the system under its own authority in a professional context</td><td>{c("Art. 3(4)")}</td></tr>
<tr><td>Importer</td><td>Brings into the EU a system that carries a non-EU provider's name</td><td>{c("Art. 3(6)")}</td></tr>
<tr><td>Distributor</td><td>Makes a system available in the supply chain without being provider or importer</td><td>{c("Art. 3(7)")}</td></tr>
</table></div>
<h2>When a deployer becomes a provider</h2>
<p>Article 25(1) shifts provider duties onto a distributor, importer or deployer that:</p>
<ul>
<li>puts its own name or trademark on a high-risk system already on the market {c("Art. 25(1)(a)")};</li>
<li>makes a substantial modification to a high-risk system {c("Art. 25(1)(b)")}; or</li>
<li>changes a system's intended purpose so that it becomes high-risk {c("Art. 25(1)(c)")}.</li>
</ul>
<h2>Reach outside the EU</h2>
<p>A company outside the EU can still be covered. The Act applies to providers and deployers in other countries where the output of the AI system is used in the EU {c("Art. 2(1)(c)")}.</p>
<div class="box scenario"><h3>Workplace scenario</h3><p>A US software company licenses a CV-ranking model, retrains it on its own data, renames it and sells it to EU employers. It is no longer just a deployer. By rebranding and substantially modifying a high-risk system, it takes on provider duties.</p></div>
"""),
 dict(n=3, minutes=60, title="Inventory and risk classification", html=f"""
<p>You can't govern AI you don't know about. Start with an <b>inventory</b>: every AI system in use, its owner, its purpose, the people it affects and your role. Then screen each one through three gates, in this order.</p>
<h2>Gate 1: Is it prohibited?</h2>
<p>Article 5 lists banned <i>uses</i>, not technologies. The same face-analysis model can be fine for unlocking a phone and banned for reading employees' emotions. The list includes:</p>
<ul>
<li>manipulative or deceptive techniques, or exploiting vulnerabilities, that cause significant harm {c("Art. 5(1)(a)-(b)")};</li>
<li>social scoring that leads to unjustified treatment {c("Art. 5(1)(c)")};</li>
<li>predicting crime based only on profiling or personality traits {c("Art. 5(1)(d)")};</li>
<li>building facial-recognition databases by untargeted scraping of the internet or CCTV {c("Art. 5(1)(e)")};</li>
<li>emotion recognition at work or in education, except for medical or safety reasons {c("Art. 5(1)(f)")};</li>
<li>biometric categorisation to infer sensitive traits such as race or sexual orientation {c("Art. 5(1)(g)")};</li>
<li>real-time remote biometric identification in public spaces for law enforcement, with narrow exceptions {c("Art. 5(1)(h)")}.</li>
</ul>
<p>These carry the highest fines: up to EUR 35 million or 7% of worldwide annual turnover, whichever is higher {c("Art. 99(3)")}. For SMEs it is whichever is lower {c("Art. 99(6)")}.</p>
<h2>Gate 2: Is it high-risk?</h2>
<p>Annex III lists high-risk use areas. Examples that catch many businesses: recruitment and selection, including filtering applications {c("Annex III 4(a)")}; and creditworthiness or credit scoring of individuals, except fraud detection {c("Annex III 5(b)")}.</p>
<h2>Gate 3: Does it need a transparency notice?</h2>
<p>Chatbots must tell people they are talking to AI unless it is obvious {c("Art. 50(1)")}. Deepfakes must be labelled {c("Art. 50")}.</p>
<h2>US overlay</h2>
<p>Colorado's rewritten law focuses on automated decision-making technology used in consequential decisions, such as hiring, lending, insurance and housing, and takes effect on 1 January 2027 {c("SB 26-189")} {V}. Flag those uses in your inventory too.</p>
<div class="box scenario"><h3>Workplace scenario</h3><p>A logistics company buys a driver camera that detects drowsiness and, on a premium tier, scores "driver mood" for performance reviews. Drowsiness detection for safety can fall under the safety exception. Mood scoring for reviews is emotion recognition at work for a non-safety purpose, which is prohibited. Switch it off in the contract and in the settings, and record the decision in the inventory.</p></div>
"""),
 dict(n=4, minutes=60, title="Impact and risk assessment", html=f"""
<p>Three different assessments often get confused. Know which one you need.</p>
<div class="tablewrap"><table>
<tr><th>Assessment</th><th>Trigger</th><th>Focus</th><th>Where</th></tr>
<tr><td>DPIA</td><td>Personal-data processing likely to cause high risk, including systematic automated evaluation with significant effects</td><td>Data protection risks to individuals</td><td>{c("GDPR Art. 35")}</td></tr>
<tr><td>FRIA</td><td>Public bodies, private entities providing public services, and deployers of credit-scoring or life/health insurance pricing AI, before using high-risk AI</td><td>Fundamental rights of affected people</td><td>{c("AI Act Art. 27")}</td></tr>
<tr><td>AI system impact assessment</td><td>Required within an ISO/IEC 42001 management system</td><td>Effects of the AI system on people and society</td><td>{c("ISO/IEC 42001 cl. 6.1")}</td></tr>
</table></div>
<p>You can run them as one integrated assessment with sections for each, as long as every required element is covered.</p>
<h2>Automated decisions under the GDPR</h2>
<p>People have the right not to be subject to a decision based <i>solely</i> on automated processing that has legal or similarly significant effects {c("GDPR Art. 22(1)")}. Where such decisions are allowed by contract or explicit consent, you must at least offer human intervention, a chance to give their view and a way to contest the decision {c("GDPR Art. 22(3)")}.</p>
<h2>Using the NIST AI RMF</h2>
<p>The framework has four functions: GOVERN, MAP, MEASURE and MANAGE {c("NIST AI 100-1")}. GOVERN is cross-cutting and runs through the other three. Use MAP to set context and find risks, MEASURE to test them, and MANAGE to treat them. NIST lists seven characteristics of trustworthy AI: valid and reliable; safe; secure and resilient; accountable and transparent; explainable and interpretable; privacy-enhanced; and fair with harmful bias managed.</p>
<h2>Measuring bias in hiring tools</h2>
<p>NYC's rules define an <b>impact ratio</b>: the selection rate of a group divided by the selection rate of the most-selected group {c("6 RCNY 5-300")}. If 40% of the top group is selected and 30% of group B, group B's impact ratio is 0.30 ÷ 0.40 = 0.75.</p>
"""),
 dict(n=5, minutes=55, title="Controls: oversight, transparency and logging", html=f"""
<h2>Human oversight</h2>
<p>Providers must design high-risk systems so people can oversee them {c("Art. 14")}. Deployers must give that oversight to people with the competence, training and authority to do it, and the support they need {c("Art. 26(2)")}.</p>
<h2>Logs</h2>
<p>Deployers must keep the logs a high-risk system generates automatically, as far as they control them, for at least six months unless other law says otherwise {c("Art. 26(6)")}.</p>
<h2>Telling people</h2>
<ul>
<li>Employers must inform workers' representatives and affected workers before using a high-risk AI system at work {c("Art. 26(7)")}.</li>
<li>Chatbots and AI-generated content need the transparency notices in {c("Art. 50")}.</li>
<li>NYC employers using an automated employment decision tool need a bias audit done within the past year, a public summary of results and notices to candidates {c("Local Law 144")}.</li>
<li>GDPR privacy notices must explain automated decision-making where it applies {c("GDPR Arts. 13-15")}.</li>
</ul>
<h2>Generative AI risks</h2>
<p>NIST's Generative AI Profile {c("NIST AI 600-1")} names risks such as <b>confabulation</b> (confident but false output), data privacy, information security and harmful bias. Controls include human review of high-stakes outputs, blocking confidential data from prompts, and testing before release.</p>
<div class="box scenario"><h3>Workplace scenario</h3><p>A bank's loan team "reviews" every AI credit decision by clicking approve on a screen that shows only the score. That is not meaningful oversight. Give reviewers the reasons behind the score, the authority to overrule it and training on when to do so, and record their decisions.</p></div>
"""),
 dict(n=6, minutes=45, title="Vendors and contracts", html=f"""
<p>Most companies buy AI rather than build it. Your duties as a deployer still apply, so your vendor process has to collect what you need.</p>
<h2>Due diligence</h2>
<p>Providers of high-risk systems must supply <b>instructions for use</b> covering, among other things, the intended purpose, accuracy levels, known risks and human-oversight measures {c("Art. 13(3)")}. Ask for them before you buy. Also ask for:</p>
<ul>
<li>the provider's risk classification and its reasoning;</li>
<li>evidence of testing for accuracy and bias on populations like yours;</li>
<li>what logs the system keeps and how you can export them;</li>
<li>how the provider will tell you about incidents and changes.</li>
</ul>
<h2>Contract terms to include</h2>
<ul>
<li>A warranty that the system is not used for prohibited practices, including in future feature releases {c("Art. 5")}.</li>
<li>Delivery and updating of instructions for use {c("Art. 13")}.</li>
<li>Log access for at least the retention period you need {c("Art. 26(6)")}.</li>
<li>Incident notification both ways {c("Art. 26(5)")}.</li>
<li>A data processing agreement where personal data is involved {c("GDPR Art. 28")}.</li>
</ul>
<h2>After you sign</h2>
<p>Deployers must monitor the system's operation based on the instructions for use and inform the provider where relevant {c("Art. 26(5)")}. Re-screen the system every time the vendor ships a significant new feature.</p>
"""),
 dict(n=7, minutes=40, title="People: AI literacy and competence", html=f"""
<p>Article 4 of the AI Act deals with AI literacy. As amended in 2026, providers and deployers must take measures to <i>support</i> the AI literacy of their staff and others using AI on their behalf, rather than <i>ensure</i> it {c("Art. 4")} {V}. The obligation still exists, so you need evidence of what you did.</p>
<h2>A defensible literacy programme</h2>
<ul>
<li><b>Role-based:</b> different content for general staff, managers, HR and recruiters, engineers and customer-facing teams.</li>
<li><b>Context-specific:</b> cover the AI tools your people actually use and your own AI policy.</li>
<li><b>Assessed:</b> a short check that shows understanding.</li>
<li><b>Recorded:</b> per person, the role, module, date, result and refresh due date.</li>
<li><b>Refreshed:</b> at least yearly, and when tools or rules change.</li>
</ul>
<h2>Competence for governance roles</h2>
<p>ISO/IEC 42001 places competence and awareness in clause 7 (Support) {c("cl. 7.2, 7.3")} and expects documented evidence of competence. People assigned to human oversight need more than literacy: they need training on the specific system {c("Art. 26(2)")}.</p>
<div class="box scenario"><h3>Workplace scenario</h3><p>An auditor asks how you meet your AI literacy duty. Showing a slide deck proves little. A report listing each person, their role, the module completed, the date, their score and the refresh date is strong evidence.</p></div>
"""),
 dict(n=8, minutes=50, title="Run, monitor and improve", html=f"""
<h2>Incidents</h2>
<p>If a deployer identifies a serious incident with a high-risk system, it must immediately inform first the provider, and then the importer or distributor and the relevant market surveillance authorities {c("Art. 26(5)")}. Providers run post-market monitoring {c("Art. 72")} and report serious incidents {c("Art. 73")}.</p>
<h2>Internal audit and review</h2>
<p>Under ISO/IEC 42001, internal audit and management review sit in clause 9 (Performance evaluation), and corrective action and continual improvement in clause 10 {c("cl. 9-10")}. Even without certification, an annual internal review of your inventory, assessments and controls is good practice.</p>
<h2>Enforcement</h2>
<div class="tablewrap"><table>
<tr><th>Law</th><th>Who enforces</th><th>Exposure</th></tr>
<tr><td>EU AI Act</td><td>National market surveillance authorities</td><td>Up to EUR 35m or 7% (prohibited practices); EUR 15m or 3% for most other duties {c("Art. 99")}</td></tr>
<tr><td>GDPR</td><td>Data protection authorities</td><td>Up to EUR 20m or 4% {c("Art. 83")}</td></tr>
<tr><td>Colorado SB 26-189</td><td>Colorado Attorney General; no private right of action; notice and 60-day cure where cure is possible</td><td>From 1 January 2027 {V}</td></tr>
</table></div>
<h2>Keeping up with change</h2>
<p>AI law changes quickly. The AI Act was amended within two years, and Colorado's law was delayed and then rewritten. Keep a dated register of the rules you rely on, check it monthly, and when something changes, update the affected assessments, policies and training, and record what you changed and when.</p>
"""),
]


# ---------------------------------------------------------------------------------------------
# Full lessons live in site/lessons/mNN.html and replace the short drafts above when present.
# Shorthand: [[Art. 5]] -> citation chip; [[?]] -> "verify" flag (statement rests on a secondary
# source and must be checked against the primary text before an SME signs off).
# Study time = reading time (200 words per minute) + the stated time of each hands-on exercise
# (<div class="box exercise" data-minutes="25">). It is computed, never typed in by hand.
import math as _math
import re as _re
from pathlib import Path as _Path

_LESSON_DIR = _Path(__file__).resolve().parent / "lessons"


def _expand(text: str) -> str:
    text = text.replace("[[?]]", V)
    return _re.sub(r"\[\[(.+?)\]\]", lambda m: c(m.group(1)), text)


for _m in MODULES:
    _f = _LESSON_DIR / f"m{_m['n']:02d}.html"
    if _f.exists():
        _m["html"] = _expand(_f.read_text(encoding="utf-8"))
    _words = len(_re.sub(r"<[^>]+>", " ", _m["html"]).split())
    _m["words"] = _words
    _m["exercise_minutes"] = sum(int(x) for x in _re.findall(r'data-minutes="(\d+)"', _m["html"]))
    _m["minutes"] = max(5, int(_math.ceil((_words / 200 + _m["exercise_minutes"]) / 5)) * 5)
