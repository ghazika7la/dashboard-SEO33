from datetime import date, timedelta

from django.core.management.base import BaseCommand

from seo.models import KeywordMetric, Site, TrafficMetric


class Command(BaseCommand):
    help = "Remplit la base de donnees avec des metriques SEO de demonstration."

    def handle(self, *args, **options):
        site, _ = Site.objects.get_or_create(
            domain="https://example.com",
            defaults={"name": "Site de demonstration"},
        )

        today = date.today()
        pages = [
            "https://example.com/",
            "https://example.com/blog/seo-audit",
            "https://example.com/blog/guide-keywords",
            "https://example.com/pricing",
        ]
        sources = ["organic", "direct", "social", "referral"]

        for i in range(30):
            day = today - timedelta(days=i)
            for idx, page in enumerate(pages):
                TrafficMetric.objects.update_or_create(
                    site=site,
                    date=day,
                    page_url=page,
                    source=sources[(i + idx) % len(sources)],
                    defaults={
                        "sessions": 120 + i * 2 + idx * 8,
                        "users": 95 + i + idx * 5,
                        "page_views": 180 + i * 3 + idx * 10,
                        "bounce_rate": 38 + (idx * 6) + (i % 7),
                        "average_session_duration": 110 + idx * 8,
                    },
                )

        keywords = [
            "audit seo technique",
            "tableau de bord seo",
            "optimiser contenu web",
            "suivi trafic organique",
            "ameliorer meta description",
        ]

        for i in range(30):
            day = today - timedelta(days=i)
            for idx, keyword in enumerate(keywords):
                KeywordMetric.objects.update_or_create(
                    site=site,
                    date=day,
                    keyword=keyword,
                    page_url=pages[idx % len(pages)],
                    defaults={
                        "clicks": 70 + idx * 7 - (i % 9),
                        "impressions": 1500 + idx * 190,
                        "ctr": 1.7 + idx * 0.6,
                        "average_position": 7.5 + idx * 1.4,
                    },
                )

        self.stdout.write(self.style.SUCCESS("Donnees SEO de demonstration ajoutees avec succes."))
