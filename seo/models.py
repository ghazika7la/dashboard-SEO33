from django.db import models
from django.utils import timezone


class Site(models.Model):
	name = models.CharField(max_length=120)
	domain = models.URLField(unique=True)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self) -> str:
		return self.name


class TrafficMetric(models.Model):
	SOURCE_CHOICES = (
		("organic", "Organique"),
		("direct", "Direct"),
		("social", "Social"),
		("referral", "Referent"),
	)

	site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name="traffic_metrics")
	date = models.DateField(default=timezone.now)
	page_url = models.URLField()
	source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="organic")
	sessions = models.PositiveIntegerField(default=0)
	users = models.PositiveIntegerField(default=0)
	page_views = models.PositiveIntegerField(default=0)
	bounce_rate = models.FloatField(default=0.0)
	average_session_duration = models.FloatField(default=0.0)

	class Meta:
		ordering = ["-date"]
		indexes = [
			models.Index(fields=["date", "source"]),
			models.Index(fields=["page_url"]),
		]

	def __str__(self) -> str:
		return f"{self.page_url} ({self.date})"


class KeywordMetric(models.Model):
	site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name="keyword_metrics")
	date = models.DateField(default=timezone.now)
	keyword = models.CharField(max_length=255)
	page_url = models.URLField()
	clicks = models.PositiveIntegerField(default=0)
	impressions = models.PositiveIntegerField(default=0)
	ctr = models.FloatField(default=0.0)
	average_position = models.FloatField(default=0.0)

	class Meta:
		ordering = ["-clicks"]
		indexes = [
			models.Index(fields=["keyword"]),
			models.Index(fields=["date"]),
		]

	def __str__(self) -> str:
		return self.keyword


class SeoRecommendation(models.Model):
	PRIORITY_CHOICES = (
		("high", "Elevee"),
		("medium", "Moyenne"),
		("low", "Faible"),
	)

	site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name="recommendations")
	title = models.CharField(max_length=180)
	recommendation = models.TextField()
	page_url = models.URLField(blank=True)
	priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="medium")
	confidence = models.FloatField(default=0.0)
	generated_by = models.CharField(max_length=60, default="nlp-engine")
	created_at = models.DateTimeField(auto_now_add=True)

	class Meta:
		ordering = ["-created_at"]

	def __str__(self) -> str:
		return self.title
