from dataclasses import dataclass
from typing import Iterable

from sklearn.feature_extraction.text import TfidfVectorizer

from .models import KeywordMetric, SeoRecommendation, Site, TrafficMetric


@dataclass
class ContentIssue:
    page_url: str
    score: float
    summary: str


class SeoNlpService:
    """Genere des recommandations actionnables a partir des signaux SEO historiques."""

    def __init__(self, site: Site) -> None:
        self.site = site

    def _keyword_corpus(self) -> list[str]:
        keywords = KeywordMetric.objects.filter(site=self.site).values_list("keyword", flat=True)
        return [keyword for keyword in keywords if keyword]

    def analyze_keyword_focus(self) -> list[ContentIssue]:
        corpus = self._keyword_corpus()
        if len(corpus) < 2:
            return []

        matrix = TfidfVectorizer(stop_words="english").fit_transform(corpus)
        density = matrix.sum(axis=1)
        issues: list[ContentIssue] = []

        for idx, keyword in enumerate(corpus):
            score = float(density[idx, 0])
            if score < 1.1:
                issues.append(
                    ContentIssue(
                        page_url="",
                        score=score,
                        summary=f"Le mot-clé '{keyword}' manque de contexte sémantique. Ajoutez des variantes et des entités liées.",
                    )
                )

        return issues[:5]

    def generate_recommendations(self) -> list[SeoRecommendation]:
        created_items: list[SeoRecommendation] = []

        weak_pages = (
            TrafficMetric.objects.filter(site=self.site, bounce_rate__gte=65)
            .order_by("-bounce_rate")
            .values("page_url", "bounce_rate")[:5]
        )

        for page in weak_pages:
            created_items.append(
                SeoRecommendation.objects.create(
                    site=self.site,
                    title="Réduire le taux de rebond",
                    recommendation=(
                        f"La page {page['page_url']} présente un taux de rebond élevé ({page['bounce_rate']:.1f}%). "
                        "Optimisez l'introduction, ajoutez des liens internes et améliorez la vitesse de chargement."
                    ),
                    page_url=page["page_url"],
                    priority="high",
                    confidence=0.86,
                    generated_by="rules+nlp",
                )
            )

        keyword_drop = (
            KeywordMetric.objects.filter(site=self.site, ctr__lt=2.0)
            .order_by("ctr")
            .values("keyword", "page_url", "ctr")[:5]
        )

        for keyword in keyword_drop:
            created_items.append(
                SeoRecommendation.objects.create(
                    site=self.site,
                    title="Optimiser la balise title/meta description",
                    recommendation=(
                        f"Le mot-clé '{keyword['keyword']}' a un CTR faible ({keyword['ctr']:.2f}%). "
                        "Testez un title plus orienté intention utilisateur et une meta description avec CTA."
                    ),
                    page_url=keyword["page_url"],
                    priority="medium",
                    confidence=0.81,
                    generated_by="rules+nlp",
                )
            )

        for issue in self.analyze_keyword_focus():
            created_items.append(
                SeoRecommendation.objects.create(
                    site=self.site,
                    title="Renforcer la couverture sémantique",
                    recommendation=issue.summary,
                    page_url=issue.page_url,
                    priority="low",
                    confidence=0.74,
                    generated_by="tfidf",
                )
            )

        return created_items


def compute_overview(metrics: Iterable[TrafficMetric]) -> dict:
    rows = list(metrics)
    if not rows:
        return {
            "sessions": 0,
            "users": 0,
            "page_views": 0,
            "avg_bounce_rate": 0.0,
        }

    sessions = sum(row.sessions for row in rows)
    users = sum(row.users for row in rows)
    page_views = sum(row.page_views for row in rows)
    avg_bounce_rate = sum(row.bounce_rate for row in rows) / len(rows)

    return {
        "sessions": sessions,
        "users": users,
        "page_views": page_views,
        "avg_bounce_rate": round(avg_bounce_rate, 2),
    }
