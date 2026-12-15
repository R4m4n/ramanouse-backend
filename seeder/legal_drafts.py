"""Lawyer-review draft templates for all 13 company-wide legal documents (Section 6.1)."""

COMPANY_LEGAL_DRAFTS: list[dict] = [
    {
        'slug': 'privacy',
        'title': 'Privacy Policy',
        'doc_type': 'privacy',
        'summary': 'How Ramanouse Labs LLP collects, uses, shares, retains, and protects personal data on ramanouse.com.',
        'sort_order': 1,
        'content_md': """# Privacy Policy (Draft for Legal Review)

**Data Fiduciary / Controller:** {{company.legal_name}} (LLPIN: {{company.llpin}})
**Registered Office:** {{company.address}}
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

> **Notice:** This document is a working legal draft awaiting formal legal review and publication.

## 1. Who We Are

{{company.legal_name}} ("Ramanouse Labs", "we", "us", "our"), a limited liability partnership incorporated in India (LLPIN: {{company.llpin}}, incorporated {{company.incorporation_date}}), operates `ramanouse.com` and related corporate pages. For personal data collected through this website, {{company.legal_name}} is the **Data Fiduciary** under India's Digital Personal Data Protection Act, 2023 (**DPDP Act**) and the **Data Controller** under the EU/UK General Data Protection Regulation (**GDPR**).

Product-specific websites and applications (such as The Modern Reveal, Kibbar, Rrii, Co-op Off-road, and Paper Trail) have their own dedicated privacy notices linked from our [Legal Hub](/legal).

## 2. Personal Data We Collect on This Website

- **Contact & Support Enquiries:** Name, email address, enquiry category, product reference, subject, message content, and—where you submit a privacy or grievance request—your request type, jurisdiction, and account identifier.
- **Job Applications:** Name, email address, phone number (optional), location, LinkedIn/portfolio URLs, CV/resume file (PDF/DOC/DOCX), optional cover note, and your timestamped consent to our [Applicant Privacy Notice](/legal/applicant-privacy).
- **Technical & Security Logs:** IP address (stored in hashed form for abuse/rate-limiting on form submissions), browser user agent, requested URL, and anti-bot verification status (Cloudflare Turnstile).
- **Analytics (Consent-Gated):** Where you grant consent in our cookie banner, Google Analytics 4 (via Google Tag Manager) and/or Microsoft Clarity collect aggregated page view, scroll, and interaction telemetry.

## 3. Purposes and Lawful Bases (GDPR Art. 6 & DPDP Act 2023)

| Purpose | Personal Data | GDPR Lawful Basis | DPDP Act Basis |
|---|---|---|---|
| Responding to contact, support, press, and partnership messages | Name, email, message | Legitimate interests / steps prior to contract | Consent / legitimate uses |
| Handling privacy rights and IT Rules 2021 grievances | Name, email, request details | Legal obligation (GDPR / DPDP / IT Rules) | Compliance with law |
| Reviewing job applications | Application fields and CV | Steps prior to entering into a contract | Consent / employment purposes |
| Protecting forms from spam & abuse | Hashed IP, Turnstile token | Legitimate interests (security) | Legitimate uses (security) |
| Website analytics & UX measurement | Usage telemetry & cookies | Consent (Art. 6(1)(a)) | Consent |

## 4. DPDP Act 2023 Notice

In accordance with Section 5 of the Digital Personal Data Protection Act, 2023:
- **Itemised Data & Purpose:** Listed in Sections 2 and 3 above.
- **Manner of Exercising Rights:** Submit requests via [Your Data Rights](/legal/your-rights), the [Contact form](/contact), or email {{privacy.email}}.
- **Grievance Redressal:** Contact our Grievance Officer at {{grievance.email}} (see [Grievance Redressal](/legal/grievance)).
- **Data Protection Board of India:** If you are unsatisfied with our grievance resolution, you have the right to lodge a complaint with the Data Protection Board of India.

## 5. Sharing and Processors

We never sell personal data. We share data only with vetted infrastructure and operational processors under contractual data-protection obligations:
- **Hosting & Infrastructure:** VPS hosting and container infrastructure storing database and private uploads.
- **Edge Protection & Captcha:** Cloudflare, Inc. (network routing, DDoS mitigation, `CF-IPCountry` edge header, and Turnstile verification).
- **Transactional Email:** Brevo (Sendinblue SAS) / configured SMTP relay for delivering enquiry notifications and acknowledgements.
- **Analytics (Only After Consent):** Google LLC (Google Tag Manager / Google Analytics 4) and Microsoft Corporation (Microsoft Clarity), loaded only when consented and never loaded when `Sec-GPC: 1` is detected for sale/sharing opt-out.

## 6. Retention

- **Job Applications & CVs:** Retained for 12 months by default (see [Applicant Privacy Notice](/legal/applicant-privacy)), then deleted automatically unless hired or extended with your consent.
- **Contact & Grievance Messages:** Retained while active and anonymized after 24 months (or longer where required for statutory/legal compliance).
- **Rate-Limit & Security Logs:** Short-lived operational window.

## 7. International Transfers

Where our processors (such as Cloudflare, Brevo, Google, or Microsoft) process data outside India or the EEA/UK, transfers rely on applicable safeguards including Standard Contractual Clauses (SCCs) and contractual security controls.

## 8. Children's Privacy

This corporate website is intended for general and professional audiences and is not directed at children under 13 (US COPPA) or under 18 without verifiable parental consent (India DPDP Act 2023). See our [Children's Privacy Policy](/legal/children).

## 9. Your Rights by Region

- **India (DPDP Act 2023):** Access summary of data, correction/updating, erasure, grievance redressal, and nomination of another individual.
- **EU / UK (GDPR / UK GDPR):** Access, rectification, erasure, restriction, data portability, objection, withdrawal of consent, and right to lodge a complaint with your supervisory authority.
- **California & US States (CCPA / CPRA):** Right to know, delete, correct, limit sensitive personal information, non-discrimination, and right to opt out of "sale" or "sharing". We honour the **Global Privacy Control (`Sec-GPC: 1`)** signal automatically.

## 10. Contact & Grievance Officer

- **Privacy Desk:** {{privacy.email}}
- **Grievance Officer:** {{grievance.name}} ({{grievance.designation}})
- **Grievance Email:** {{grievance.email}}
- **Phone:** {{grievance.phone}}
- **Postal Address:** {{grievance.address}}
- **Version History:** View past versions at [Privacy Policy History](/legal/privacy/history).
""",
    },
    {
        'slug': 'terms',
        'title': 'Website Terms of Use',
        'doc_type': 'terms',
        'summary': 'Terms governing access to and use of ramanouse.com.',
        'sort_order': 2,
        'content_md': """# Website Terms of Use (Draft for Legal Review)

**Operator:** {{company.legal_name}} (LLPIN: {{company.llpin}})
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

## 1. Acceptance of Terms

By accessing `ramanouse.com` (the "Website"), operated by {{company.legal_name}} ("Ramanouse Labs", "we", "us"), you agree to these Website Terms of Use and our [Acceptable Use Policy](/legal/acceptable-use). Individual products, apps, and games have separate terms linked on their respective product pages and on the [Legal Hub](/legal).

## 2. Permitted Use

You may browse the Website, review product documentation, submit bona fide enquiries or job applications, and consume our public RSS/JSON feeds for personal or editorial reference. Automated scraping that degrades availability or bypasses rate limits is prohibited.

## 3. Intellectual Property

All trademarks, wordmarks (`Ramanouse`, `Ramanouse Labs`), logos, visual designs, editorial articles, and source code published on the Website belong to {{company.legal_name}} or their respective licensors. Third-party platform badges (Google Play, App Store) remain the property of their respective owners.

## 4. Third-Party Links

This Website links to product domains operated by {{company.legal_name}} (such as `themodernreveal.com`, `kibbar.com`, and `rrii.in`) and external sites (such as app stores and social platforms). External sites are governed by their own terms and policies.

## 5. Disclaimers & Limitation of Liability

The Website is provided on an "as is" and "as available" basis without warranties of any kind. To the fullest extent permitted by applicable law, {{company.legal_name}} shall not be liable for indirect, incidental, or consequential damages arising from your use of the Website.

## 6. Indemnity

You agree to indemnify {{company.legal_name}} against third-party claims arising out of your unlawful use of the Website or violation of these Terms.

## 7. Governing Law & Jurisdiction

These Terms are governed by the laws of India. Subject to mandatory consumer-protection rules in your jurisdiction, courts located at **{{company.jurisdiction_city}}** shall have exclusive jurisdiction.

## 8. Changes & Contact

We may update these Terms from time to time; changes appear in [Version History](/legal/terms/history). Questions: {{legal.email}}.
""",
    },
    {
        'slug': 'cookies',
        'title': 'Cookie Policy',
        'doc_type': 'cookies',
        'summary': 'Cookies, local storage, consent controls, and analytics tools used on ramanouse.com.',
        'sort_order': 3,
        'content_md': """# Cookie Policy (Draft for Legal Review)

**Operator:** {{company.legal_name}}
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

## 1. How We Use Cookies & Storage

We use strictly necessary browser storage (such as your theme preference and your cookie consent choice) and, only where permitted or consented, analytics cookies to understand site usage.

## 2. Cookie & Storage Inventory

| Name | Provider | Purpose | Duration | Category |
|---|---|---|---|---|
| `ramanouse_consent` | Ramanouse Labs (`ramanouse.com`) | Stores your cookie consent preferences (necessary, analytics, marketing) | 180 days | Necessary |
| `ramanouse-theme` (localStorage) | Ramanouse Labs | Remembers your light/dark theme override | Persistent until cleared | Necessary |
| `__cf_bm` / Turnstile token | Cloudflare | Bot management and form submission protection | Session / short-lived | Necessary |
| `_ga`, `_ga_*` | Google Analytics / GTM | Aggregated page traffic and referral measurement | Up to 2 years | Analytics (consented) |
| `_clck`, `_clsk` | Microsoft Clarity | Session diagnostics, clicks, and scroll heatmaps | Up to 1 year | Analytics (consented) |

## 3. Consent Mode v2 & Global Privacy Control

- **Default Denied:** Analytics and marketing consent signals default to `denied` until you opt in.
- **Region-Aware Banner:** Visitors from the EU, EEA, UK, and Switzerland (or wherever edge country detection is unavailable) see an opt-in banner with equally prominent **Accept all**, **Reject all**, and **Customise** options.
- **Global Privacy Control (`Sec-GPC: 1`):** If your browser sends `Sec-GPC: 1`, non-essential analytics/marketing sharing is treated as opted out automatically.
- **Changing Your Choice:** Click **Cookie settings** in the website footer at any time to update or withdraw consent.

## 4. Contact

Questions about cookies may be sent to {{privacy.email}}.
""",
    },
    {
        'slug': 'acceptable-use',
        'title': 'Acceptable Use Policy',
        'doc_type': 'acceptable-use',
        'summary': 'Rules against abuse, automation, impersonation, and unlawful activity across Ramanouse products.',
        'sort_order': 4,
        'content_md': """# Acceptable Use Policy (Draft for Legal Review)

**Operator:** {{company.legal_name}}
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

You agree not to misuse `ramanouse.com` or any product operated by {{company.legal_name}}. Prohibited conduct includes:
1. Attempting unauthorized access to our APIs, admin panel, private CV storage, or infrastructure.
2. Submitting spam, automated form floods, malware payloads, or fraudulent privacy/grievance notices.
3. Impersonating {{company.legal_name}}, its personnel, or other users.
4. Reverse engineering, cheating, or interfering with multiplayer integrity in our games and apps.
5. Uploading or transmitting unlawful, infringing, defamatory, or harmful content.

Violations may result in rate-limiting, IP blocking, account termination, or legal action. Report abuse to {{legal.email}} or security vulnerabilities via [Responsible Disclosure](/legal/security).
""",
    },
    {
        'slug': 'disclaimer',
        'title': 'Disclaimer',
        'doc_type': 'disclaimer',
        'summary': 'General informational disclaimers for corporate, product, and roadmap content.',
        'sort_order': 5,
        'content_md': """# Disclaimer (Draft for Legal Review)

**Operator:** {{company.legal_name}}
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

## 1. Informational Purpose Only

Content on `ramanouse.com`, including product previews, blog posts, and roadmap descriptions, is provided for general informational purposes only and does not constitute legal, financial, medical, or professional advice.

## 2. Products in Development

Products marked **Coming soon** or **Beta** (including Co-op Off-road and Paper Trail) describe active works in progress. Features, supported platforms, and release schedules may change prior to launch.

## 3. No Warranties

While we strive for accuracy, {{company.legal_name}} makes no representation or warranty regarding completeness, uptime, or fitness for a particular purpose. Contact: {{general.email}}.
""",
    },
    {
        'slug': 'children',
        'title': "Children's Privacy Policy",
        'doc_type': 'children',
        'summary': 'Compliance with US COPPA, India DPDP Act 2023 parental consent rules, and GDPR-K.',
        'sort_order': 6,
        'content_md': """# Children's Privacy Policy (Draft for Legal Review)

**Operator:** {{company.legal_name}}
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

## 1. Age Thresholds

- **India (DPDP Act 2023):** Individuals under 18 years of age are treated as children and require verifiable parental or guardian consent before personal data processing, and we do not engage in behavioral tracking or targeted advertising directed at children.
- **United States (COPPA):** We do not knowingly collect personal information from children under 13 without verifiable parental consent.
- **EU / UK (GDPR-K):** Digital consent thresholds apply (13–16 depending on Member State).

## 2. How Our Games & Apps Handle Age

Each app and game states in its dedicated per-app privacy notice (under `/legal/apps/[product]/privacy`) whether it is child-directed or intended for older audiences, whether age-gating is applied, and whether personalized advertising is disabled.

## 3. Parental Requests

If you are a parent or guardian and believe your child has provided personal data to us without required consent, please email {{privacy.email}} or our Grievance Officer ({{grievance.email}}) for immediate verification and deletion.
""",
    },
    {
        'slug': 'grievance',
        'title': 'Grievance Redressal Policy',
        'doc_type': 'grievance',
        'summary': 'Statutory Grievance Officer details and timelines under India IT Rules 2021 and DPDP Act 2023.',
        'sort_order': 7,
        'content_md': """# Grievance Redressal Policy (Draft for Legal Review)

**Operator:** {{company.legal_name}} (LLPIN: {{company.llpin}})
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

## 1. Grievance Officer Details (IT Rules 2021 Rule 3(2) & DPDP Act 2023)

- **Name:** {{grievance.name}}
- **Designation:** {{grievance.designation}}
- **Email:** {{grievance.email}}
- **Phone:** {{grievance.phone}}
- **Address:** {{grievance.address}}
- **Business Hours:** {{company.business_hours}}

## 2. How to File a Grievance

You may submit a grievance via email to {{grievance.email}} or through our [Contact form](/contact) by selecting **Grievance** (which automatically routes to the grievance inbox and issues a reference number).

## 3. Resolution Timelines

- **Acknowledgement:** Within **24 hours** of receipt (automated reference number issued upon web submission).
- **Resolution:** Within **15 days** from the date of receipt (or shorter statutory timeframe for urgent takedown matters under applicable Indian law).
- **Escalation:** For personal data grievances unresolved to your satisfaction, you may appeal to the **Data Protection Board of India** once operational.
""",
    },
    {
        'slug': 'your-rights',
        'title': 'Your Data Rights',
        'doc_type': 'your-rights',
        'summary': 'How to submit access, correction, deletion, portability, and CCPA opt-out requests.',
        'sort_order': 8,
        'content_md': """# Your Data Rights (Draft for Legal Review)

**Operator:** {{company.legal_name}}
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

## 1. Rights Available to You

Depending on where you reside (India DPDP Act, EU/UK GDPR, or US state laws including CCPA/CPRA), you may request:
- **Access / Know:** Confirmation and a copy of personal data we hold about you.
- **Correction:** Updating inaccurate or incomplete personal data.
- **Deletion / Erasure:** Removal of personal data no longer necessary or where consent is withdrawn.
- **Portability:** Receiving structured personal data you provided to us (GDPR).
- **Opt-Out / Limit:** Withdrawing consent for analytics cookies or opting out of any "sale" or "sharing" (we do not sell personal data, and we honour `Sec-GPC: 1` headers).
- **Nomination (India DPDP Act):** Nominating another individual to exercise rights on your behalf in the event of death or incapacity.

## 2. Submitting a Request & Identity Verification

Use our [Contact form](/contact) (select **Legal / privacy request**) or email {{privacy.email}}. To protect your account, we verify identity by confirming access to your registered email address or matching product account metadata.

## 3. Response Timelines

- **GDPR / UK GDPR:** Within **1 month** (extendable by up to 2 months for complex requests with notice).
- **CCPA / CPRA:** Within **45 days** (extendable by 45 days with notice).
- **India DPDP Act 2023:** Promptly and within statutory timelines (acknowledged within 24 hours via our grievance channel).
""",
    },
    {
        'slug': 'data-deletion',
        'title': 'Company-Wide Data Deletion Guide',
        'doc_type': 'data-deletion',
        'summary': 'How to request deletion of personal data across Ramanouse Labs websites, apps, and games.',
        'sort_order': 9,
        'content_md': """# Data & Account Deletion Instructions (Draft for Legal Review)

**Operator:** {{company.legal_name}}
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

## 1. Website Enquiries & Job Applications

To delete a website enquiry, support ticket, or submitted job application/CV before the end of its standard retention window, submit a **Deletion** request via our [Contact page](/contact) or email {{privacy.email}} from the same email address used in your submission.

## 2. Product-Specific Deletion Pages

- **The Modern Reveal (TMR):** [themodernreveal.com/data-deletion](https://themodernreveal.com/data-deletion)
- **Kibbar:** [kibbar.com/privacy](https://kibbar.com/privacy)
- **Rrii:** [rrii.in/legal/privacy](https://rrii.in/legal/privacy)
- **Co-op Off-road:** [Co-op Off-road Data Deletion](/legal/apps/co-op-off-road/data-deletion)
- **Paper Trail:** [Paper Trail Data Deletion](/legal/apps/paper-trail/data-deletion)

## 3. Verification & Processing

Verified deletion requests are processed within **30 days**. Backups expire automatically according to our backup rotation schedule.
""",
    },
    {
        'slug': 'copyright',
        'title': 'Copyright & Takedown Policy',
        'doc_type': 'copyright',
        'summary': 'Procedure for submitting intellectual property infringement and counter-notices.',
        'sort_order': 10,
        'content_md': """# Copyright & Takedown Policy (Draft for Legal Review)

**Operator:** {{company.legal_name}} (LLPIN: {{company.llpin}})
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

## 1. Filing an Infringement Notice

If you believe content hosted on `ramanouse.com` infringes your copyright or trademark, send a written notice to {{legal.email}} (or via [Grievance Redressal](/legal/grievance)) including:
1. Identification of the copyrighted work or mark claimed to be infringed.
2. Exact URL(s) on `ramanouse.com` where the material appears.
3. Your full name, organization, postal address, telephone number, and email address.
4. A good-faith statement that the disputed use is not authorized by the rights holder, its agent, or the law.
5. A statement under penalty of perjury that the information is accurate and you are authorized to act on behalf of the owner.

## 2. Counter-Notices

If material was removed in error, the affected party may submit a counter-notice to {{legal.email}} explaining the basis for restoration.
""",
    },
    {
        'slug': 'security',
        'title': 'Responsible Disclosure Policy',
        'doc_type': 'security',
        'summary': 'Guidelines for reporting security vulnerabilities safely to Ramanouse Labs.',
        'sort_order': 11,
        'content_md': """# Responsible Disclosure Policy (Draft for Legal Review)

**Operator:** {{company.legal_name}}
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

## 1. Reporting a Vulnerability

If you discover a security vulnerability affecting `ramanouse.com`, `api.ramanouse.com`, or any Ramanouse Labs product, please report it privately to **{{security.email}}** or via our [Contact form](/contact) (select **Security report**). See also `/.well-known/security.txt`.

## 2. Safe Harbour & Rules

We will not initiate legal action against researchers who:
- Act in good faith and avoid accessing, modifying, or exfiltrating personal data belonging to others.
- Avoid denial-of-service attacks, social engineering, spam, or physical intrusion.
- Allow us reasonable time to remediate the issue before public disclosure.

## 3. Bug Bounty

{{company.legal_name}} does not currently operate a paid bug bounty program; we gratefully acknowledge valid reports with responsible remediation updates.
""",
    },
    {
        'slug': 'accessibility',
        'title': 'Accessibility Statement',
        'doc_type': 'accessibility',
        'summary': 'Commitment to WCAG 2.2 AA conformance across ramanouse.com.',
        'sort_order': 12,
        'content_md': """# Accessibility Statement (Draft for Legal Review)

**Operator:** {{company.legal_name}}
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

## 1. Standards Target

{{company.legal_name}} aims to conform to **WCAG 2.2 Level AA** across `ramanouse.com`. Key practices include keyboard-accessible navigation and mega-menus, high-contrast color tokens in both dark and light modes, semantic HTML landmarks and headings, visible emerald focus rings, descriptive alt text, and `prefers-reduced-motion` support.

## 2. Feedback & Assistance

If you encounter an accessibility barrier on any page, please write to {{support.email}} or submit a message via [Contact](/contact) describing the page URL and assistive technology used.
""",
    },
    {
        'slug': 'applicant-privacy',
        'title': 'Applicant Privacy Notice',
        'doc_type': 'applicant-privacy',
        'summary': 'How candidate data and CVs submitted on /careers are processed and retained.',
        'sort_order': 13,
        'content_md': """# Applicant Privacy Notice (Draft for Legal Review)

**Data Fiduciary / Controller:** {{company.legal_name}} (LLPIN: {{company.llpin}})
**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}

## 1. Data Collected

When you apply for a role on `ramanouse.com/careers`, we collect your name, email address, optional phone number, location, portfolio/LinkedIn URLs, CV/resume file, cover note, and your consent record.

## 2. Purpose & Storage

We use your application solely to evaluate your candidacy, communicate during recruitment, and comply with employment laws. CVs are stored in private non-public storage and accessed only by authorized hiring reviewers via short-lived signed URLs.

## 3. Retention (12 Months Default)

Unless you are hired (in which case records transfer to employee HR records) or ask us earlier to delete your application, we delete applications and CVs automatically **12 months** after submission.

## 4. Candidate Rights

You may withdraw your application or request access, correction, or early deletion at any time by writing to {{careers.email}} or {{privacy.email}}.
""",
    },
]
