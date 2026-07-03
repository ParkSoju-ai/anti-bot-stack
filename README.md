# Zero-Cost AI Bot / Scraper Defense Stack

A layered defense against AI scrapers and automated attacks, built entirely
from free/open-source software. No paid service required.

```
Internet -> nginx (rate limiting)
         -> Anubis (proof-of-work challenge; blocks headless scrapers)
         -> Flask/Django app (honeypot route, canary content, llms.txt)

CrowdSec watches all the logs above and auto-bans repeat offenders
at the edge via the firewall bouncer.
```

## Why this instead of just running Anubis alone

Anubis by itself is one layer — a proof-of-work gate. It's excellent at what
it does, but on its own it doesn't catch bots that ignore JavaScript
challenges entirely, doesn't give you evidence when your content does get
scraped, and doesn't auto-ban repeat offenders using outside threat intel.
This repo wires four complementary layers together so they cover each
other's blind spots:

- Anubis stops scrapers that execute JavaScript and respect challenges.
- The honeypot/tarpit catches scrapers that **don't** — ones parsing raw
  HTML and following every link, including ones no real user would ever
  click.
- CrowdSec turns repeat offenders (from either of the above) into
  edge-level IP bans, and shares/receives reputation data with a free
  community network, so you're not starting from zero.
- Canary strings give you proof after the fact — something none of the
  above provide on their own — if content shows up somewhere it shouldn't.

None of these four pieces is hard to set up individually. The value here is
that they're already wired to log to and reinforce each other, with a
tested config to start from instead of a blank page.

## License

The original integration code in this repo (Dockerfile, nginx config,
Anubis bot policy, the Flask/Django honeypot app, and this README) is MIT
licensed — see [LICENSE](./LICENSE). Anubis, CrowdSec, nginx, and Flask/
Django are separate open-source projects with their own licenses (all
permissive) — see the LICENSE file for details and links.



| Piece | Job | Cost |
|---|---|---|
| **Anubis** | Forces a compute-cost proof-of-work puzzle before serving any page. Breaks the economics of mass scraping without blocking real browsers. | Free, self-hosted |
| **Honeypot/tarpit** (`/internal/data-export-2024.csv`) | A link hidden via CSS, never in your sitemap or robots.txt allow list. Only an indiscriminate scraper following every `<a>` tag will hit it. Response drips one byte every 2 seconds instead of erroring out fast. | Free, ~80 lines of code |
| **Canary strings** | Unique markers seeded into real pages. If they surface elsewhere later, that's evidence of scraping. | Free |
| **CrowdSec** | Parses your logs locally and shares/receives IP reputation with a global community — you get threat intel other users already paid the detection cost for. | Free, self-hosted |
| **nginx rate limiting** | Caps requests per IP before they even reach the app. | Free |
| **llms.txt / robots.txt** | Gives well-behaved AI crawlers a cheap curated summary instead of forcing them to scrape everything, and formally documents what's authorized. | Free |

## Setup

1. **Pick your app.** Flask is wired up by default in `flask_app/`. If
   you're on Django, use `django_app/honeypot_app/` — add it to
   `INSTALLED_APPS`, include its `urls.py`, and point
   `app/Dockerfile`'s COPY/CMD at your Django project instead.

2. **Add the hidden honeypot link** to your real site's base template,
   copying the pattern in `flask_app/templates/index.html`. Never add
   `/internal/data-export-2024.csv` to your sitemap.

3. **Seed a canary string** into a couple of real pages (see
   `CANARY_STRING` in `app.py`). Generate your own random one and keep
   it private so you can search for it later.

4. **Bring the stack up:**
   ```bash
   docker compose up -d --build
   ```

5. **Generate the CrowdSec bouncer key** (one-time):
   ```bash
   docker exec -it crowdsec cscli bouncers add firewall-bouncer
   ```
   Paste the output into `crowdsec/bouncer.key`, then:
   ```bash
   docker compose restart crowdsec-firewall-bouncer
   ```

6. **Subscribe to free CrowdSec community blocklists** for extra
   coverage:
   ```bash
   docker exec -it crowdsec cscli collections install crowdsecurity/base-http-scenarios
   docker exec -it crowdsec cscli collections install crowdsecurity/http-cve
   ```

## Tuning

- **Anubis `DIFFICULTY`** in `docker-compose.yml`: raise it if scrapers
  are still getting through, lower it if real users on slow devices
  complain about load time.
- **nginx rate limits**: `general` zone is 10 req/s per IP with burst 20;
  `api` zone is tighter at 3 req/s. Adjust to your real traffic patterns
  — watch `logs/nginx/access.log` for a week before tightening further.
- **Anubis `botPolicy.json`**: add/remove user-agent patterns as you see
  new scraper signatures in your logs. Declared AI crawlers (GPTBot,
  ClaudeBot, PerplexityBot, etc.) are set to CHALLENGE, not ALLOW or DENY
  — decide your own policy on whether to let them through based on
  whether you want AI-search visibility or not.

## Checking whether it's working

- `docker logs crowdsec` shows real-time decisions (bans/challenges).
- `cscli decisions list` (run inside the crowdsec container) shows
  currently-banned IPs and why.
- `logs/honeypot.log` shows every honeypot hit — anything in here is
  confirmed indiscriminate scraping, not a false positive, since no
  real user or well-behaved crawler can find that link.
- Periodically search the web / ask an AI assistant a question likely to
  surface your content, and check whether your canary string appears.

## Limitations, honestly

- This raises the cost of scraping you; it doesn't make it impossible.
  Sophisticated, well-funded scrapers (residential proxies + fingerprint
  spoofing + PoW-solving) can still get through — see the "Anti-Bot
  Detection in 2026" landscape, where this arms race is described as
  continuous. This stack is proportionate for small/medium sites, not a
  guarantee for high-value targets already being hit by dedicated
  adversaries.
- Test the honeypot and rate limits in staging first — an overly
  aggressive Anubis difficulty or nginx limit can degrade real user
  experience or break legitimate crawlers you actually want (e.g.
  Googlebot, which is allow-listed in `botPolicy.json` by default).
- `bouncer.key` and any real canary strings should never be committed to
  a public repo.
