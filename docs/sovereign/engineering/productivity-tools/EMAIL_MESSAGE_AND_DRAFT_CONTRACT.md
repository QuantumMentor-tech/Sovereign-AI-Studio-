# Email Message and Local Draft Contract

- Local `.eml` inspection only (`email.policy.default`, max 500 MIME parts, max 100 attachments).
- Email HTML is sanitized to text; scripts, forms, remote images, and 1x1 tracking pixels are blocked.
- Drafts (`sovereign_email_drafts`) support optimistic revision checks, BCC warnings, and secret scanning. No `email.send`, SMTP, IMAP, or POP3 capability exists.
