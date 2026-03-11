from datetime import datetime

from django.db.models import Sum
from rest_framework import status
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView

from .google_services import GoogleDataService
from .models import KeywordMetric, SeoRecommendation, Site, TrafficMetric
from .serializers import KeywordMetricSerializer, SeoRecommendationSerializer, TrafficMetricSerializer
from .services import SeoNlpService, compute_overview


def _parse_date(raw_value: str | None):
	if not raw_value:
		return None
	try:
		return datetime.strptime(raw_value, "%Y-%m-%d").date()
	except ValueError:
		return None


def _base_traffic_queryset(request):
	queryset = TrafficMetric.objects.all()
	start_date = _parse_date(request.query_params.get("start_date"))
	end_date = _parse_date(request.query_params.get("end_date"))
	page = request.query_params.get("page")
	source = request.query_params.get("source")

	if start_date:
		queryset = queryset.filter(date__gte=start_date)
	if end_date:
		queryset = queryset.filter(date__lte=end_date)
	if page:
		queryset = queryset.filter(page_url__icontains=page)
	if source:
		queryset = queryset.filter(source=source)

	return queryset


class DashboardOverviewView(APIView):
	def get(self, request):
		traffic_qs = _base_traffic_queryset(request)
		overview = compute_overview(traffic_qs)

		top_pages = (
			traffic_qs.values("page_url")
			.annotate(total_views=Sum("page_views"), total_sessions=Sum("sessions"))
			.order_by("-total_views")[:10]
		)
		top_keywords = (
			KeywordMetric.objects.values("keyword", "clicks", "ctr", "average_position")
			.order_by("-clicks")[:10]
		)

		time_series = (
			traffic_qs.values("date")
			.annotate(
				sessions=Sum("sessions"),
				page_views=Sum("page_views"),
				users=Sum("users"),
			)
			.order_by("date")
		)

		return Response(
			{
				"overview": overview,
				"time_series": list(time_series),
				"top_pages": list(top_pages),
				"top_keywords": list(top_keywords),
			}
		)


class TrafficMetricsView(APIView):
	def get(self, request):
		queryset = _base_traffic_queryset(request)[:200]
		serializer = TrafficMetricSerializer(queryset, many=True)
		return Response(serializer.data)


class KeywordMetricsView(APIView):
	def get(self, request):
		queryset = KeywordMetric.objects.all().order_by("-clicks")
		keyword = request.query_params.get("keyword")
		if keyword:
			queryset = queryset.filter(keyword__icontains=keyword)
		serializer = KeywordMetricSerializer(queryset[:200], many=True)
		return Response(serializer.data)


class RecommendationListView(APIView):
	def get(self, request):
		recs = SeoRecommendation.objects.all()[:100]
		serializer = SeoRecommendationSerializer(recs, many=True)
		return Response(serializer.data)


class RecommendationGenerateView(APIView):
	def post(self, request):
		site = Site.objects.first()
		if not site:
			return Response({"detail": "Aucun site configuré."}, status=status.HTTP_400_BAD_REQUEST)

		service = SeoNlpService(site)
		generated = service.generate_recommendations()
		serializer = SeoRecommendationSerializer(generated, many=True)
		return Response(serializer.data, status=status.HTTP_201_CREATED)


class GoogleSyncView(APIView):
	permission_classes = [IsAdminUser]

	def post(self, request):
		site, _ = Site.objects.get_or_create(name="Mon site", domain="https://example.com")
		service = GoogleDataService()

		analytics_rows = service.collect_analytics()
		keyword_rows = service.collect_search_console()

		for row in analytics_rows:
			TrafficMetric.objects.update_or_create(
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

		for row in keyword_rows:
			KeywordMetric.objects.update_or_create(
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

		return Response(
			{
				"message": "Synchronisation Google terminée.",
				"analytics_rows": len(analytics_rows),
				"keyword_rows": len(keyword_rows),
				"google_configured": service.is_configured(),
			},
			status=status.HTTP_200_OK,
		)
