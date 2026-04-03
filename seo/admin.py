from django.contrib import admin
from .models import KeywordMetric, SeoRecommendation, Site, TrafficMetric


class PermissionedModelAdmin(admin.ModelAdmin):
	"""Superuser has full access; staff must have explicit model permissions."""

	def _perm_name(self, action: str) -> str:
		return f"{self.opts.app_label}.{action}_{self.opts.model_name}"

	def has_module_permission(self, request):
		if request.user.is_superuser:
			return True
		if not request.user.is_staff:
			return False
		return any(
			request.user.has_perm(self._perm_name(action))
			for action in ("view", "add", "change", "delete")
		)

	def has_view_permission(self, request, obj=None):
		if request.user.is_superuser:
			return True
		if not request.user.is_staff:
			return False
		return request.user.has_perm(self._perm_name("view")) or request.user.has_perm(self._perm_name("change"))

	def has_add_permission(self, request):
		if request.user.is_superuser:
			return True
		if not request.user.is_staff:
			return False
		return request.user.has_perm(self._perm_name("add"))

	def has_change_permission(self, request, obj=None):
		if request.user.is_superuser:
			return True
		if not request.user.is_staff:
			return False
		return request.user.has_perm(self._perm_name("change"))

	def has_delete_permission(self, request, obj=None):
		if request.user.is_superuser:
			return True
		if not request.user.is_staff:
			return False
		return request.user.has_perm(self._perm_name("delete"))


@admin.register(Site)
class SiteAdmin(PermissionedModelAdmin):
	list_display = ("id", "name", "domain", "created_at")
	search_fields = ("name", "domain")


@admin.register(TrafficMetric)
class TrafficMetricAdmin(PermissionedModelAdmin):
	list_display = ("date", "page_url", "source", "sessions", "bounce_rate")
	list_filter = ("source", "date")
	search_fields = ("page_url",)


@admin.register(KeywordMetric)
class KeywordMetricAdmin(PermissionedModelAdmin):
	list_display = ("date", "keyword", "clicks", "ctr", "average_position")
	search_fields = ("keyword", "page_url")
	list_filter = ("date",)


@admin.register(SeoRecommendation)
class SeoRecommendationAdmin(PermissionedModelAdmin):
	list_display = ("created_at", "title", "priority", "confidence", "generated_by")
	list_filter = ("priority", "generated_by")
	search_fields = ("title", "recommendation", "page_url")
