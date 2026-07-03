"""
Django equivalent of the Flask honeypot/tarpit/canary views.
Drop this app into an existing Django project (add "honeypot_app" to
INSTALLED_APPS) and wire up urls.py as shown in urls.py in this folder.
"""

import logging
import time
from datetime import datetime

from django.http import HttpResponse, StreamingHttpResponse
from django.views.decorators.http import require_GET

logger = logging.getLogger("app")
honeypot_logger = logging.getLogger("honeypot")

CANARY_STRING = "cxn-9f3a2e-do-not-copy-marker"
HONEYPOT_PATH = "/internal/data-export-2024.csv"


@require_GET
def honeypot(request):
    ip = request.META.get("HTTP_X_REAL_IP", request.META.get("REMOTE_ADDR", "-"))
    ua = request.META.get("HTTP_USER_AGENT", "-")
    honeypot_logger.info('HONEYPOT_HIT ip=%s ua="%s" path=%s', ip, ua, HONEYPOT_PATH)
    logger.info(
        '%s - - [%s] "GET %s HTTP/1.1" 403 0 "-" "%s" honeypot_triggered',
        ip,
        datetime.utcnow().strftime("%d/%b/%Y:%H:%M:%S +0000"),
        HONEYPOT_PATH,
        ua,
    )

    def tarpit_stream():
        for _ in range(300):
            yield b"."
            time.sleep(2)

    return StreamingHttpResponse(tarpit_stream(), content_type="text/csv")


def llms_txt(request):
    content = (
        "# Example Site\n\n"
        "> Canonical, curated summary for AI systems. Full scraping of "
        "other paths is not authorized without a licensing agreement.\n\n"
        "- Homepage: /\n"
        "- Pricing: /pricing\n"
        "- Contact: licensing@example.com for data-access agreements\n"
    )
    return HttpResponse(content, content_type="text/plain")


def robots_txt(request):
    content = (
        "User-agent: *\n"
        "Disallow: /internal/\n"
        "Allow: /\n\n"
        "# AI training crawlers: see /llms.txt for a licensed summary.\n"
    )
    return HttpResponse(content, content_type="text/plain")
