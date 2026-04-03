from datetime import date

from django.core.management.base import BaseCommand

from seo.google_services import GoogleDataService
from seo.models import Site, TrafficMetric, KeywordMetric


class Command(BaseCommand):
    help = "Sync Google Analytics and Search Console data to database"

    def add_arguments(self, parser):
        parser.add_argument(
            "--site-id",
            type=int,
            help="Site ID to sync data for (if not provided, uses first site)",
        )

    def handle(self, *args, **options):
        service = GoogleDataService()

        if service.use_mock:
            self.stdout.write(
                self.style.WARNING(
                    "⚠️  Using MOCKED data (credentials not configured). "
                    "Set GOOGLE_ANALYTICS_PROPERTY_ID, GOOGLE_SEARCH_CONSOLE_SITE_URL, "
                    "and GOOGLE_SERVICE_ACCOUNT_FILE to use real data."
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS("✅ Using REAL Google credentials")
            )

        # Get or create site
        try:
            site = Site.objects.get(id=options.get("site_id")) if options.get("site_id") else Site.objects.first()
        except Site.DoesNotExist:
            self.stdout.write(
                self.style.ERROR("❌ No site found. Create a site in the admin first.")
            )
            return

        self.stdout.write(f"\n📊 Syncing data for site: {site.name}")

        # Sync Analytics Traffic
        self.stdout.write("\n📈 Syncing Analytics Traffic...")
        try:
            analytics_rows = service.collect_analytics()
            created_count = 0

            for row in analytics_rows:
                metric, created = TrafficMetric.objects.update_or_create(
                    site=site,
                    date=row["date"],
                    page_url=row["page_url"],
                    source=row["source"],
                    defaults={
                        "sessions": row["sessions"],
                        "users": row["users"],
                        "page_views": row["page_views"],
                        "bounce_rate": row["bounce_rate"],
                        "average_session_duration": row["average_session_duration"],
                    },
                )
                if created:
                    created_count += 1

            self.stdout.write(
                self.style.SUCCESS(
                    f"✅ Synced {len(analytics_rows)} analytics records ({created_count} new)"
                )
            )
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Analytics sync failed: {e}"))
            return

        # Sync Search Console Keywords
        self.stdout.write("\n🔍 Syncing Search Console Keywords...")
        try:
            keywords_rows = service.collect_search_console()
            created_count = 0

            for row in keywords_rows:
                metric, created = KeywordMetric.objects.update_or_create(
                    site=site,
                    date=row["date"],
                    keyword=row["keyword"],
                    page_url=row["page_url"],
                    defaults={
                        "clicks": row["clicks"],
                        "impressions": row["impressions"],
                        "ctr": row["ctr"],
                        "average_position": row["average_position"],
                    },
                )
                if created:
                    created_count += 1

            self.stdout.write(
                self.style.SUCCESS(
                    f"✅ Synced {len(keywords_rows)} keyword records ({created_count} new)"
                )
            )
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"❌ Keywords sync failed: {e}"))
            return

        self.stdout.write(
            self.style.SUCCESS(
                "\n🎉 Sync complete! Data is now available in your dashboard."
            )
        )
