from django.contrib.auth.models import User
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


class CurrentUserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "full_name", "is_staff", "is_superuser"]

    def get_full_name(self, obj: User) -> str:
        return obj.get_full_name().strip() or obj.username


class AdminUserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField(required=False, write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "username", "email", "is_staff", "is_superuser", "full_name", "password"]
        read_only_fields = ["id", "username", "email", "is_staff", "is_superuser"]

    def to_representation(self, instance: User):
        representation = super().to_representation(instance)
        representation["full_name"] = instance.get_full_name().strip() or instance.username
        return representation

    def update(self, instance: User, validated_data):
        full_name = validated_data.pop("full_name", None)
        password = validated_data.pop("password", None)

        if full_name is not None:
            parts = full_name.strip().split()
            instance.first_name = parts[0] if parts else ""
            instance.last_name = " ".join(parts[1:]) if len(parts) > 1 else ""

        if password:
            instance.set_password(password)

        instance.save()
        return instance
