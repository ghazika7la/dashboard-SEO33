from rest_framework import serializers

from .models import KeywordMetric, SeoRecommendation, Site, TrafficMetric


class SiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Site
        fields = ["id", "name", "domain"]


class TrafficMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrafficMetric
        fields = [
            "id",
            "date",
            "page_url",
            "source",
            "sessions",
            "users",
            "page_views",
            "bounce_rate",
            "average_session_duration",
        ]


class KeywordMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = KeywordMetric
        fields = [
            "id",
            "date",
            "keyword",
            "page_url",
            "clicks",
            "impressions",
            "ctr",
            "average_position",
        ]


class SeoRecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SeoRecommendation
        fields = [
            "id",
            "title",
            "recommendation",
            "page_url",
            "priority",
            "confidence",
            "generated_by",
            "created_at",
        ]
