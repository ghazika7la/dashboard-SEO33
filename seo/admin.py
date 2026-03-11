from django.contrib import admin
from .models import KeywordMetric, SeoRecommendation, Site, TrafficMetric


@admin.register(Site)
class SiteAdmin(admin.ModelAdmin):
	list_display = ("id", "name", "domain", "created_at")
	search_fields = ("name", "domain")


@admin.register(TrafficMetric)
class TrafficMetricAdmin(admin.ModelAdmin):
	list_display = ("date", "page_url", "source", "sessions", "bounce_rate")
	list_filter = ("source", "date")
	search_fields = ("page_url",)


@admin.register(KeywordMetric)
class KeywordMetricAdmin(admin.ModelAdmin):
	list_display = ("date", "keyword", "clicks", "ctr", "average_position")
	search_fields = ("keyword", "page_url")
	list_filter = ("date",)


@admin.register(SeoRecommendation)
class SeoRecommendationAdmin(admin.ModelAdmin):
	list_display = ("created_at", "title", "priority", "confidence", "generated_by")
	list_filter = ("priority", "generated_by")
	search_fields = ("title", "recommendation", "page_url")
