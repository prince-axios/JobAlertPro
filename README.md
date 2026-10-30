# JobAlertPro
Instant Pushover notifications (Android) for new job openings, one portal at a time.

| Portal | Entry point | DB | Pushover token env var |
|--------|-------------|----|------------------------|
| Turing | `main.py` | `jobs.sqlite3` | `PUSHOVER_TOKEN` |
| micro1 | `micro1_main.py` | `micro1_jobs.sqlite3` | `PUSHOVER_TOKEN_MICRO1` |
| SME Careers (Pakistan) | `sme_main.py` | `sme_jobs.sqlite3` | `PUSHOVER_TOKEN_SME` |
| DataAnnotation | `dataannotation_main.py` | `dataannotation_jobs.sqlite3` | `PUSHOVER_TOKEN_DATAANNOTATION` |

## Local setup
Create a `.env` next to the scripts (gitignored):

```
PUSHOVER_USER=<your user key>
PUSHOVER_TOKEN=<turing app token>
PUSHOVER_TOKEN_MICRO1=<micro1 app token>
MICRO1_PROXY_URL=<optional, http://user:pass@host:port>
PUSHOVER_TOKEN_SME=<SME Careers app token>
SME_PROXY_URL=<optional, same format>
PUSHOVER_TOKEN_DATAANNOTATION=<DataAnnotation app token>
DATAANNOTATION_PROXY_URL=<optional, same format>
```

Notifications go to all your active Pushover devices; set `PUSHOVER_DEVICE` (comma-separated names) to limit them.

Run `python micro1_main.py --notify` (or `sme_main.py` / `dataannotation_main.py`). On the first run (empty DB) jobs are stored silently;
pass `--notify-on-seed` to be notified for those too.

## GitHub Actions
Add repo secrets `PUSHOVER_USER`, `PUSHOVER_TOKEN` and `PUSHOVER_TOKEN_MICRO1`, `MICRO1_PROXY_URL`, `PUSHOVER_TOKEN_SME`, `PUSHOVER_TOKEN_DATAANNOTATION` and (optionally) `SME_PROXY_URL` / `DATAANNOTATION_PROXY_URL`.

DataAnnotation has no API: its home page server-renders every role card, so `dataannotation_notifier` parses the HTML.
Its entries are role categories (e.g. "Software Engineer"), not individual postings.
micro1's API blocks GitHub's datacenter IPs (403 from its load balancer), so micro1 requests go through the proxy.
The hourly workflow runs each portal, then commits the DBs and alert pages.
