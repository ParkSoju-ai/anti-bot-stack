"""
Include this in your project's root urls.py, e.g.:

    from django.urls import path, include

    urlpatterns = [
        ...
        path("", include("honeypot_app.urls")),
    ]

Make sure /internal/data-export-2024.csv is added to the hidden link in
your base template (mirroring flask_app/templates/index.html) and is
NEVER referenced in your sitemap.xml or real navigation.
"""

from django.urls import path

from . import views

urlpatterns = [
    path("internal/data-export-2024.csv", views.honeypot, name="honeypot"),
    path("llms.txt", views.llms_txt, name="llms_txt"),
    path("robots.txt", views.robots_txt, name="robots_txt"),
]
