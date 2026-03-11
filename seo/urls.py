from django.urls import path

from .views import (
    DashboardOverviewView,
    GoogleSyncView,
    KeywordMetricsView,
    RecommendationGenerateView,
    RecommendationListView,
    TrafficMetricsView,
)

urlpatterns = [
    path("dashboard/overview/", DashboardOverviewView.as_view(), name="dashboard-overview"),
    path("dashboard/traffic/", TrafficMetricsView.as_view(), name="dashboard-traffic"),
    path("dashboard/keywords/", KeywordMetricsView.as_view(), name="dashboard-keywords"),
    path("recommendations/", RecommendationListView.as_view(), name="recommendation-list"),
    path("recommendations/generate/", RecommendationGenerateView.as_view(), name="recommendation-generate"),
    path("sync/google/", GoogleSyncView.as_view(), name="sync-google"),
]
