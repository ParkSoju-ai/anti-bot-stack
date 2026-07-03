"""
Zero-cost bot/scraper defense — Flask reference implementation.

Three mechanisms live here, on top of the Anubis PoW gate and CrowdSec
edge blocking configured in docker-compose.yml:

1. Honeypot / tarpit route: a link that's in the HTML but hidden via CSS
   (see templates/base.html) and NEVER in robots.txt's allow list or the
   sitemap. Real users and well-behaved crawlers never touch it. Anything
   that requests it is, by definition, following every <a> tag on the
   page — i.e. an indiscriminate scraper. We log it and feed it an
   infinite slow-drip response instead of an error (an error just makes
   the scraper retry or move on quickly).

2. Canary content: unique, traceable strings seeded into a couple of
   real pages. If that exact string ever turns up in someone else's
   dataset or AI output later, it's proof your content was scraped from
   this route — useful for takedown requests or licensing conversations.

3. Structured logging in a format CrowdSec's log parser can consume
   directly, so repeat offenders get IP-banned automatically at the edge.
"""

import logging
import time
import uuid
from datetime import datetime

from flask import Flask, Response, render_template, request, stream_with_context

app = Flask(__name__)

# --- Logging setup: plain text lines CrowdSec's nginx/http scenarios
# can correlate against, plus a dedicated honeypot log for easy review. ---
logging.basicConfig(
    filename="/var/log/app/app.log",
    level=logging.INFO,
    format="%(asctime)s %(message)s",
)
honeypot_log = logging.getLogger("honeypot")
honeypot_handler = logging.FileHandler("/var/log/app/honeypot.log")
honeypot_handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
honeypot_log.addHandler(honeypot_handler)
honeypot_log.setLevel(logging.INFO)


@app.route("/")
def home():
    return render_template("index.html", canary=CANARY_STRING)


# --- Canary content ---------------------------------------------------
# A unique marker per-deploy. Swap this for something you generate once
# and keep secret, then periodically search the web / AI outputs for it.
CANARY_STRING = "cxn-9f3a2e-do-not-copy-marker"


@app.route("/pricing")
def pricing():
    # Seed the canary naturally inside real content, e.g. as an HTML
    # comment or a zero-width-styled span, not as visible text.
    return render_template("pricing.html", canary=CANARY_STRING)


# --- Honeypot / tarpit --------------------------------------------------
HONEYPOT_PATH = "/internal/data-export-2024.csv"


@app.route(HONEYPOT_PATH)
def honeypot():
    ip = request.headers.get("X-Real-IP", request.remote_addr)
    ua = request.headers.get("User-Agent", "-")
    honeypot_log.info(f"HONEYPOT_HIT ip={ip} ua=\"{ua}\" path={HONEYPOT_PATH}")

    # Also emit a line in the standard app log in a format that mirrors
    # nginx's access log, so CrowdSec's generic HTTP scenarios pick it up
    # as a suspicious/malicious hit and can escalate to a ban.
    logging.info(
        f'{ip} - - [{datetime.utcnow().strftime("%d/%b/%Y:%H:%M:%S +0000")}] '
        f'"GET {HONEYPOT_PATH} HTTP/1.1" 403 0 "-" "{ua}" honeypot_triggered'
    )

    def tarpit_stream():
        # Drip a byte every couple seconds, forever (capped here at 10
        # minutes so we don't hold sockets open indefinitely). This wastes
        # the scraper's connection pool and time budget instead of giving
        # it a fast 403 it can shrug off and retry elsewhere.
        for _ in range(300):
            yield b"."
            time.sleep(2)

    return Response(stream_with_context(tarpit_stream()), mimetype="text/csv")


# --- llms.txt: give well-behaved AI crawlers a cheap, curated summary
# instead of making them scrape your whole site to understand it. -------
@app.route("/llms.txt")
def llms_txt():
    content = (
        "# Example Site\n\n"
        "> Canonical, curated summary for AI systems. Full scraping of "
        "other paths is not authorized without a licensing agreement.\n\n"
        "- [Homepage](/): overview\n"
        "- [Pricing](/pricing): current plans\n"
        "- Contact: licensing@example.com for data-access agreements\n"
    )
    return Response(content, mimetype="text/plain")


@app.route("/robots.txt")
def robots_txt():
    content = (
        "User-agent: *\n"
        "Disallow: /internal/\n"
        "Allow: /\n\n"
        "# AI training crawlers: see /llms.txt for a licensed summary.\n"
        "# Full-site scraping requires a data-access agreement.\n"
    )
    return Response(content, mimetype="text/plain")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
