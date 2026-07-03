# Contributing

Thanks for considering a contribution. This repo is a template/reference
integration, not a framework, so contributions are especially valuable when
they come from real deployment experience.

## Good contributions

- New/updated user-agent signatures for `anubis/botPolicy.json` as scraper
  behavior changes.
- Additional honeypot patterns (e.g. hidden form fields, decoy API
  endpoints) that catch scrapers the current tarpit misses.
- CrowdSec scenario tweaks that reduce false positives on real users.
- Fixes to the nginx rate-limit tuning based on real traffic data.
- Corrections to setup steps that didn't work on your OS/platform.

## Before opening a PR

1. Test your change against `docker compose up -d --build` locally — make
   sure the stack still comes up cleanly.
2. If you're changing the honeypot or tarpit logic, confirm a normal
   browser session (not following hidden links) never triggers it —
   false positives against real users are worse than missed bots.
3. Keep secrets, real canary strings, and real bouncer keys out of your
   commits. Check `.gitignore` covers what you're adding if it's
   sensitive.
4. One change per PR where possible — makes review faster.

## Reporting issues

Open a GitHub issue with:
- What you expected vs. what happened
- Relevant log lines from `logs/` (redact IPs if you'd rather not share
  them publicly)
- Your OS and Docker version

## Not in scope for this repo

- General Anubis/CrowdSec bugs — please report those upstream at
  [TecharoHQ/anubis](https://github.com/TecharoHQ/anubis) or
  [crowdsecurity/crowdsec](https://github.com/crowdsecurity/crowdsec).
- Feature requests that turn this into a full SaaS/dashboard product —
  that's a reasonable idea, but probably belongs in a separate repo built
  on top of this one rather than in this template.
