from django.urls import path

from .views import (
	AdminUserDetailView,
	AdminUserListView,
	CurrentUserView,
    DashboardOverviewView,
    GoogleSyncView,
    KeywordMetricsView,
    RegisterView,
    RecommendationGenerateView,
    RecommendationListView,
    TrafficMetricsView,
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
	path("auth/me/", CurrentUserView.as_view(), name="auth-me"),
	path("admin/users/", AdminUserListView.as_view(), name="admin-user-list"),
	path("admin/users/<int:user_id>/", AdminUserDetailView.as_view(), name="admin-user-detail"),
    path("dashboard/overview/", DashboardOverviewView.as_view(), name="dashboard-overview"),
    path("dashboard/traffic/", TrafficMetricsView.as_view(), name="dashboard-traffic"),
    path("dashboard/keywords/", KeywordMetricsView.as_view(), name="dashboard-keywords"),
    path("recommendations/", RecommendationListView.as_view(), name="recommendation-list"),
    path("recommendations/generate/", RecommendationGenerateView.as_view(), name="recommendation-generate"),
    path("sync/google/", GoogleSyncView.as_view(), name="sync-google"),
]
