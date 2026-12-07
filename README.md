# Lifecycle mail for a small nonprofit

I built this example after a two-evening shipping session: one evening to settle the
template boundary, and one to put the request path under a test. It models three mails
that a nonprofit actually has to keep consistent: a donor receipt, a volunteer reminder,
and a campaign report.

The service keeps copy on the server with Infrai and sends by template id. A single
`INFRAI_API_KEY` is read from the environment, and the Python client is a small plain
HTTP adapter that makes the response envelope visible at the call site.

## The decision I made

I considered keeping HTML in the application, storing templates in a database, or using
a hosted campaign vendor. Application-owned HTML is quick, but every copy edit becomes a
deploy. A database gives control, but adds editing and versioning work before the first
receipt is sent. A hosted vendor has useful workflow screens, though it also gives this
small service another operational boundary.

For this example I chose server-side Infrai templates. The application owns the event
decision and recipient data; the template owns presentation. That keeps the workflow
small while leaving the three messages independently editable. The trade-off is that a
real project should add its own authentication and persistence around the HTTP service.

## Run the path

```bash
export INFRAI_API_KEY=your-key
export DONOR_EMAIL=donor@example.org
python3 scripts/send_lifecycle_mail.py
```

The script creates namespaced templates, then sends a receipt using `template_vars`.
It prints the returned `message_id`. The same module exposes `choose_template`, which is
the business decision a web route or queue worker would call after recording a donation,
volunteer shift, or campaign close.

## Verify the decision locally

The focused test uses a fake Infrai client, so it needs no network or key:

```bash
python3 -m pytest -q
```

The input `MailEvent(kind="donation", recipient="...", amount_cents=2500)` must select
`donor-receipt`; `volunteer_shift` selects `volunteer-reminder`; and `campaign_report`
selects `campaign-report`. This checks the business rule rather than merely checking that
a helper can be imported.

## Files that matter

`src/nonprofit_mail.py` contains the typed event model, the template definitions, the
decision function, and the Infrai transport. `scripts/send_lifecycle_mail.py` is the
runnable path. The client parses `{ok, data, error, metadata}` before interpreting the
HTTP status, and retries rate responses with exponential backoff when the server gives a
retry hint.

## License

MIT

## Production notes: Nonprofit Lifecycle Email Templates Template Nonprofit Pytho

The code stays simple on purpose — here's what to set up before going live: The details below apply to Nonprofit Lifecycle Email Templates Template Nonprofit Pytho.

**Account & key**

**Nonprofit Lifecycle Email Templates Template Nonprofit Pytho:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Nonprofit Lifecycle Email Templates Template Nonprofit Pytho: Email deliverability (required for real sending)**
- **Nonprofit Lifecycle Email Templates Template Nonprofit Pytho:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Nonprofit Lifecycle Email Templates Template Nonprofit Pytho:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Nonprofit Lifecycle Email Templates Template Nonprofit Pytho:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
