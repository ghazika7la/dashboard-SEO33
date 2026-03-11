from datetime import date, timedelta

from django.conf import settings


class GoogleDataService:
    """
    Placeholder service for Google Analytics and Search Console.
    In production, replace mocked values with authenticated API calls.
    """

    def collect_analytics(self) -> list[dict]:
        # Keep mocked data deterministic so dashboards remain testable without external credentials.
        base_day = date.today() - timedelta(days=6)
        pages = [
            "https://example.com/",
            "https://example.com/blog/seo-audit",
            "https://example.com/contact",
            "https://example.com/services/content-marketing",
        ]

        rows = []
        for i in range(7):
            for page in pages:
                rows.append(
                    {
                        "date": base_day + timedelta(days=i),
                        "page_url": page,
                        "source": "organic" if i % 2 == 0 else "direct",
                        "sessions": 110 + i * 8,
                        "users": 90 + i * 5,
                        "page_views": 160 + i * 11,
                        "bounce_rate": 42.0 + i,
                        "average_session_duration": 95.0 + i * 3,
                    }
                )

        return rows

    def collect_search_console(self) -> list[dict]:
        keywords = [
            "audit seo technique",
            "optimisation contenu seo",
            "ameliorer taux de rebond",
            "dashboard seo analytics",
        ]
        rows = []

        for idx, keyword in enumerate(keywords, start=1):
            rows.append(
                {
                    "date": date.today(),
                    "keyword": keyword,
                    "page_url": "https://example.com/blog/seo-audit",
                    "clicks": 55 - idx * 4,
                    "impressions": 1300 + idx * 120,
                    "ctr": 3.8 - idx * 0.4,
                    "average_position": 8.2 + idx,
                }
            )

        return rows

    def is_configured(self) -> bool:
        return bool(
            settings.GOOGLE_ANALYTICS_PROPERTY_ID
            and settings.GOOGLE_SEARCH_CONSOLE_SITE_URL
            and settings.GOOGLE_SERVICE_ACCOUNT_FILE
        )
