from datetime import datetime
import re

from django.contrib.auth.models import User
from django.db.models import Sum
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.permissions import BasePermission
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings

from .google_services import GoogleDataService
from .models import KeywordMetric, SeoRecommendation, Site, TrafficMetric
from .serializers import (
	AdminUserSerializer,
	CurrentUserSerializer,
	KeywordMetricSerializer,
	SeoRecommendationSerializer,
	TrafficMetricSerializer,
)
from .services import SeoNlpService, compute_overview


def _generate_username_from_email(email: str) -> str:
	base = email.split("@")[0].strip().lower()
	base = re.sub(r"[^a-z0-9._-]", "", base)
	if not base:
		base = "user"

	username = base
	index = 1
	while User.objects.filter(username=username).exists():
		username = f"{base}{index}"
		index += 1

	return username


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


class IsSuperUser(BasePermission):
	def has_permission(self, request, view):
		return bool(request.user and request.user.is_authenticated and request.user.is_superuser)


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
		site_url = settings.GOOGLE_SEARCH_CONSOLE_SITE_URL or "https://example.com"
		site, _ = Site.objects.get_or_create(name="Mon site", domain=site_url)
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


class RegisterView(APIView):
	permission_classes = [AllowAny]
	authentication_classes = []

	def post(self, request):
		name = (request.data.get("name") or "").strip()
		email = (request.data.get("email") or "").strip().lower()
		password = request.data.get("password") or ""

		if not name or not email or not password:
			return Response({"detail": "Nom, email et mot de passe sont requis."}, status=status.HTTP_400_BAD_REQUEST)

		if len(password) < 8:
			return Response({"detail": "Le mot de passe doit contenir au moins 8 caracteres."}, status=status.HTTP_400_BAD_REQUEST)

		if User.objects.filter(email=email).exists():
			return Response({"detail": "Un compte existe deja avec cet email."}, status=status.HTTP_400_BAD_REQUEST)

		username = _generate_username_from_email(email)
		name_parts = name.split()
		first_name = name_parts[0] if name_parts else ""
		last_name = " ".join(name_parts[1:]) if len(name_parts) > 1 else ""

		user = User.objects.create_user(
			username=username,
			email=email,
			password=password,
			first_name=first_name,
			last_name=last_name,
		)

		refresh = RefreshToken.for_user(user)

		return Response(
			{
				"id": user.id,
				"username": user.username,
				"email": user.email,
				"is_staff": user.is_staff,
				"is_superuser": user.is_superuser,
				"access": str(refresh.access_token),
				"refresh": str(refresh),
			},
			status=status.HTTP_201_CREATED,
		)


class CurrentUserView(APIView):
	def get(self, request):
		serializer = CurrentUserSerializer(request.user)
		return Response(serializer.data)


class AdminUserListView(APIView):
	permission_classes = [IsSuperUser]

	def get(self, request):
		users = User.objects.all().order_by("id")
		serializer = AdminUserSerializer(users, many=True)
		return Response(serializer.data)


class AdminUserDetailView(APIView):
	permission_classes = [IsSuperUser]

	def patch(self, request, user_id: int):
		try:
			user = User.objects.get(pk=user_id)
		except User.DoesNotExist:
			return Response({"detail": "Utilisateur introuvable."}, status=status.HTTP_404_NOT_FOUND)

		serializer = AdminUserSerializer(user, data=request.data, partial=True)
		serializer.is_valid(raise_exception=True)
		serializer.save()
		return Response(serializer.data)
