import os
from datetime import date, datetime, timedelta

from django.conf import settings
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build


class GoogleDataService:
    """
    Google Analytics 4 Data API and Google Search Console integration.
    Automatically uses mocked data if credentials are not configured.
    """

    def __init__(self):
        self.use_mock = not self._validate_credentials()
        self.credentials = None
        if not self.use_mock:
            self.credentials = self._load_credentials()

    def _validate_credentials(self) -> bool:
        """Check if all required Google configuration is present."""
        return bool(
            settings.GOOGLE_ANALYTICS_PROPERTY_ID
            and settings.GOOGLE_SEARCH_CONSOLE_SITE_URL
            and settings.GOOGLE_SERVICE_ACCOUNT_FILE
            and os.path.exists(settings.GOOGLE_SERVICE_ACCOUNT_FILE)
        )

    def _load_credentials(self) -> Credentials:
        """Load Google Cloud service account credentials."""
        try:
            credentials = Credentials.from_service_account_file(
                settings.GOOGLE_SERVICE_ACCOUNT_FILE,
                scopes=[
                    "https://www.googleapis.com/auth/analytics.readonly",
                    "https://www.googleapis.com/auth/webmasters.readonly",
                ],
            )
            return credentials
        except Exception as e:
            print(f"Error loading credentials: {e}")
            self.use_mock = True
            return None

    def collect_analytics(self) -> list[dict]:
        """Fetch data from Google Analytics 4 API or return mocked data only when not configured."""
        if self.use_mock:
            return self._mock_analytics()

        return self._fetch_real_analytics()

    def _fetch_real_analytics(self) -> list[dict]:
        """Fetch real data from Google Analytics 4 Data API."""
        analytics = build(
            "analyticsdata", "v1beta", credentials=self.credentials
        )

        request = {
            "dateRanges": [
                {
                    "startDate": str(date.today() - timedelta(days=7)),
                    "endDate": str(date.today()),
                }
            ],
            "dimensions": [
                {"name": "date"},
                {"name": "pagePath"},
                {"name": "sessionDefaultChannelGroup"},
            ],
            "metrics": [
                {"name": "sessions"},
                {"name": "totalUsers"},
                {"name": "screenPageViews"},
                {"name": "bounceRate"},
                {"name": "averageSessionDuration"},
            ],
        }

        response = analytics.properties().runReport(
            property=f"properties/{settings.GOOGLE_ANALYTICS_PROPERTY_ID}",
            body=request,
        ).execute()

        rows = []
        for row in response.get("rows", []):
            raw_dimensions = row.get("dimensionValues", [])
            raw_metrics = row.get("metricValues", [])
            dimensions = [item.get("value", "") for item in raw_dimensions]
            values = [item.get("value", "0") for item in raw_metrics]

            # Extract values with safe defaults
            metric_data = {
                "date": self._parse_ga4_date(dimensions[0]) if dimensions else date.today(),
                "page_url": f"https://{self._extract_domain()}{dimensions[1]}" if len(dimensions) > 1 else "",
                "source": dimensions[2] if len(dimensions) > 2 else "direct",
                "sessions": int(values[0]) if values else 0,
                "users": int(values[1]) if len(values) > 1 else 0,
                "page_views": int(values[2]) if len(values) > 2 else 0,
                "bounce_rate": (float(values[3]) * 100.0) if len(values) > 3 else 0.0,
                "average_session_duration": float(values[4]) if len(values) > 4 else 0.0,
            }
            rows.append(metric_data)

        return rows

    def collect_search_console(self) -> list[dict]:
        """Fetch data from Google Search Console API or return mocked data only when not configured."""
        if self.use_mock:
            return self._mock_search_console()

        return self._fetch_real_search_console()

    def _fetch_real_search_console(self) -> list[dict]:
        """Fetch real data from Google Search Console API."""
        webmasters = build(
            "webmasters", "v3", credentials=self.credentials
        )

        request = {
            "startDate": str(date.today() - timedelta(days=7)),
            "endDate": str(date.today()),
            "dimensions": ["date", "query", "page"],
            "rowLimit": 100,
        }

        response = (
            webmasters.searchanalytics()
            .query(siteUrl=settings.GOOGLE_SEARCH_CONSOLE_SITE_URL, body=request)
            .execute()
        )

        rows = []
        for row in response.get("rows", []):
            metric_data = {
                "date": date.fromisoformat(row.get("keys", [""])[0])
                if row.get("keys")
                else date.today(),
                "keyword": row.get("keys", ["", ""])[1] if len(row.get("keys", [])) > 1 else "",
                "page_url": row.get("keys", ["", "", ""])[2] if len(row.get("keys", [])) > 2 else "",
                "clicks": int(row.get("clicks", 0)),
                "impressions": int(row.get("impressions", 0)),
                "ctr": float(row.get("ctr", 0)) * 100,  # Convert to percentage
                "average_position": float(row.get("position", 0)),
            }
            rows.append(metric_data)

        return rows

    def _extract_domain(self) -> str:
        """Extract domain from site URL."""
        url = settings.GOOGLE_SEARCH_CONSOLE_SITE_URL
        return url.replace("https://", "").replace("http://", "").rstrip("/")

    def _parse_ga4_date(self, raw_value: str) -> date:
        """GA4 date dimension returns YYYYMMDD."""
        try:
            return datetime.strptime(raw_value, "%Y%m%d").date()
        except ValueError:
            return date.today()

    def _mock_analytics(self) -> list[dict]:
        """Return mocked analytics data for testing."""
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

    def _mock_search_console(self) -> list[dict]:
        """Return mocked search console data for testing."""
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
        """Check if credentials are properly configured."""
        return self._validate_credentials()
