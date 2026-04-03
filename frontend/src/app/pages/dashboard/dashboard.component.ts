import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { BaseChartDirective } from 'ng2-charts';
import { forkJoin } from 'rxjs';
import { AuthService } from '../../services/auth/auth.service';
import { DashboardApiService, DashboardFilters as ApiFilters, TrafficMetricResponse } from '../../services/dashboard-api.service';

type SortKey = 'date' | 'visitors' | 'pageViews' | 'sessions' | 'bounceRate';
type SortDirection = 'asc' | 'desc';

interface TrafficRow {
  date: string;
  page: string;
  source: string;
  visitors: number;
  pageViews: number;
  sessions: number;
  bounceRate: number;
}

interface DashboardFilters {
  startDate: string;
  endDate: string;
  pageQuery: string;
  source: string;
}

interface DashboardViewModel {
  rows: TrafficRow[];
  cards: {
    visitors: number;
    pageViews: number;
    sessions: number;
    bounceRate: number;
  };
  timeSeries: Array<{ date: string; visitors: number; pageViews: number; sessions: number }>;
  topPages: Array<{ page: string; visitors: number; pageViews: number; sessions: number }>;
  sources: Array<{ source: string; visitors: number; pageViews: number; sessions: number }>;
}

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, FormsModule, BaseChartDirective, RouterLink],
  templateUrl: './dashboard.component.html',
})
export class DashboardComponent {
  sourceOptions: Array<{ value: string; label: string }> = [{ value: '', label: 'Toutes les sources' }];

  readonly sortLabelMap: Record<SortKey, string> = {
    date: 'Date',
    visitors: 'Visiteurs',
    pageViews: 'Pages vues',
    sessions: 'Sessions',
    bounceRate: 'Taux de rebond',
  };

  filters: DashboardFilters = {
    startDate: '',
    endDate: '',
    pageQuery: '',
    source: '',
  };

  sortKey: SortKey = 'date';
  sortDirection: SortDirection = 'desc';
  urlValidationMessage = '';
  urlValidationError = false;

  viewModel: DashboardViewModel = {
    rows: [],
    cards: { visitors: 0, pageViews: 0, sessions: 0, bounceRate: 0 },
    timeSeries: [],
    topPages: [],
    sources: [],
  };

  trafficChartData = {
    labels: [] as string[],
    datasets: [
      { data: [] as number[], label: 'Visiteurs', borderColor: '#1066e0', backgroundColor: 'rgba(16,102,224,0.18)' },
      { data: [] as number[], label: 'Pages vues', borderColor: '#0f172a', backgroundColor: 'rgba(15,23,42,0.15)' },
      { data: [] as number[], label: 'Sessions', borderColor: '#f97316', backgroundColor: 'rgba(249,115,22,0.18)' },
    ],
  };

  sourceChartData = {
    labels: [] as string[],
    datasets: [
      {
        data: [] as number[],
        backgroundColor: ['#1066e0', '#0f172a', '#f97316', '#10b981'],
      },
    ],
  };

  constructor(
    private readonly dashboardApi: DashboardApiService,
    private readonly auth: AuthService,
    private readonly router: Router,
  ) {
    this.setDefaultDateRange();
    this.syncCurrentUserRole();
    this.applyFilters();
  }

  private setDefaultDateRange(): void {
    const today = new Date();
    const start = new Date(today);
    start.setDate(today.getDate() - 7);

    this.filters.startDate = this.toDateInput(start);
    this.filters.endDate = this.toDateInput(today);
  }

  private toDateInput(value: Date): string {
    const year = value.getFullYear();
    const month = String(value.getMonth() + 1).padStart(2, '0');
    const day = String(value.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
  }

  get userName(): string {
    return this.auth.currentUserName();
  }

  get isSuperuser(): boolean {
    return this.auth.isSuperuser();
  }

  private syncCurrentUserRole(): void {
    this.auth.fetchCurrentUser().subscribe({
      next: () => {
        // Role flags are persisted in session by AuthService.
      },
      error: () => {
        // Keep dashboard usable even if role refresh fails.
      },
    });
  }

  applyFilters(): void {
    const token = this.auth.getToken();
    if (!token) {
      return;
    }

    const apiFilters: ApiFilters = {
      start_date: this.filters.startDate || undefined,
      end_date: this.filters.endDate || undefined,
      page: this.filters.pageQuery || undefined,
      source: this.filters.source || undefined,
    };

    forkJoin([
      this.dashboardApi.getOverview(apiFilters, token),
      this.dashboardApi.getTraffic(apiFilters, token),
    ]).subscribe({
      next: ([overviewResponse, trafficResponse]) => {
        this.viewModel = this.buildViewModel(overviewResponse, trafficResponse);

        this.trafficChartData.labels = this.viewModel.timeSeries.map((row) => row.date);
        this.trafficChartData.datasets[0].data = this.viewModel.timeSeries.map((row) => row.visitors);
        this.trafficChartData.datasets[1].data = this.viewModel.timeSeries.map((row) => row.pageViews);
        this.trafficChartData.datasets[2].data = this.viewModel.timeSeries.map((row) => row.sessions);

        this.sourceChartData.labels = this.viewModel.sources.map((row) => this.sourceLabel(row.source));
        this.sourceChartData.datasets[0].data = this.viewModel.sources.map((row) => row.sessions);
      },
      error: () => {
        this.viewModel = {
          rows: [],
          cards: { visitors: 0, pageViews: 0, sessions: 0, bounceRate: 0 },
          timeSeries: [],
          topPages: [],
          sources: [],
        };
      },
    });
  }

  private buildViewModel(
    overviewResponse: {
      overview: { sessions: number; users: number; page_views: number; avg_bounce_rate: number };
      time_series: Array<{ date: string; sessions: number; users: number; page_views: number }>;
    },
    trafficResponse: TrafficMetricResponse[],
  ): DashboardViewModel {
    const rows: TrafficRow[] = trafficResponse.map((row) => ({
      date: row.date,
      page: row.page_url,
      source: row.source,
      visitors: row.users,
      pageViews: row.page_views,
      sessions: row.sessions,
      bounceRate: row.bounce_rate,
    }));

    const sortedRows = [...rows].sort((a, b) => {
      const left = a[this.sortKey];
      const right = b[this.sortKey];
      if (typeof left === 'string' && typeof right === 'string') {
        return this.sortDirection === 'asc' ? left.localeCompare(right) : right.localeCompare(left);
      }
      return this.sortDirection === 'asc' ? Number(left) - Number(right) : Number(right) - Number(left);
    });

    const byPage = new Map<string, { visitors: number; pageViews: number; sessions: number }>();
    const bySource = new Map<string, { visitors: number; pageViews: number; sessions: number }>();

    sortedRows.forEach((row) => {
      const currentPage = byPage.get(row.page) ?? { visitors: 0, pageViews: 0, sessions: 0 };
      currentPage.visitors += row.visitors;
      currentPage.pageViews += row.pageViews;
      currentPage.sessions += row.sessions;
      byPage.set(row.page, currentPage);

      const currentSource = bySource.get(row.source) ?? { visitors: 0, pageViews: 0, sessions: 0 };
      currentSource.visitors += row.visitors;
      currentSource.pageViews += row.pageViews;
      currentSource.sessions += row.sessions;
      bySource.set(row.source, currentSource);
    });

    const sources = Array.from(bySource.entries())
      .map(([source, values]) => ({ source, ...values }))
      .sort((a, b) => b.sessions - a.sessions);

    this.sourceOptions = [
      { value: '', label: 'Toutes les sources' },
      ...Array.from(bySource.keys()).sort().map((source) => ({ value: source, label: this.sourceLabel(source) })),
    ];

    return {
      rows: sortedRows,
      cards: {
        visitors: overviewResponse.overview.users,
        pageViews: overviewResponse.overview.page_views,
        sessions: overviewResponse.overview.sessions,
        bounceRate: overviewResponse.overview.avg_bounce_rate,
      },
      timeSeries: overviewResponse.time_series.map((row) => ({
        date: row.date,
        visitors: row.users,
        pageViews: row.page_views,
        sessions: row.sessions,
      })),
      topPages: Array.from(byPage.entries())
        .map(([page, values]) => ({ page, ...values }))
        .sort((a, b) => b.pageViews - a.pageViews)
        .slice(0, 8),
      sources,
    };
  }

  validatePageInput(): void {
    const value = this.filters.pageQuery.trim();

    if (!value) {
      this.urlValidationError = true;
      this.urlValidationMessage = 'Le champ Page est vide. Saisissez une URL ou un chemin.';
      return;
    }

    if (value.includes(' ')) {
      this.urlValidationError = true;
      this.urlValidationMessage = 'URL invalide: des espaces ont ete detectes.';
      return;
    }

    if (value.startsWith('/')) {
      this.urlValidationError = false;
      this.urlValidationMessage = 'Chemin valide. Exemple accepte: /blog/article-seo';
      return;
    }

    const lowerValue = value.toLowerCase();
    if (lowerValue.startsWith('www.')) {
      this.urlValidationError = true;
      this.urlValidationMessage = 'Il manque le protocole. Utilisez https://www.votresite.com/...';
      return;
    }

    if (lowerValue.startsWith('htp://') || lowerValue.startsWith('htps://')) {
      this.urlValidationError = true;
      this.urlValidationMessage = 'Faute detectee dans le protocole. Utilisez http:// ou https://';
      return;
    }

    try {
      const parsed = new URL(value);
      if (parsed.protocol !== 'http:' && parsed.protocol !== 'https:') {
        this.urlValidationError = true;
        this.urlValidationMessage = 'Protocole non supporte. Utilisez uniquement http:// ou https://';
        return;
      }

      if (!parsed.hostname.includes('.')) {
        this.urlValidationError = true;
        this.urlValidationMessage = 'Nom de domaine incomplet. Exemple: https://monsite.com/page';
        return;
      }

      this.urlValidationError = false;
      this.urlValidationMessage = 'URL valide.';
    } catch {
      this.urlValidationError = true;
      this.urlValidationMessage = 'Format URL invalide. Exemple correct: https://monsite.com/blog/seo';
    }
  }

  resetFilters(): void {
    this.filters = {
      startDate: '',
      endDate: '',
      pageQuery: '',
      source: '',
    };
    this.sortKey = 'date';
    this.sortDirection = 'desc';
    this.urlValidationMessage = '';
    this.urlValidationError = false;
    this.applyFilters();
  }

  changeSorting(sortKey: SortKey): void {
    if (this.sortKey === sortKey) {
      this.sortDirection = this.sortDirection === 'asc' ? 'desc' : 'asc';
    } else {
      this.sortKey = sortKey;
      this.sortDirection = 'desc';
    }
    this.applyFilters();
  }

  logout(): void {
    this.auth.logout();
    void this.router.navigate(['/login']);
  }

  sourceLabel(source: TrafficRow['source']): string {
    const labels: Record<string, string> = {
      organic: 'Organic',
      direct: 'Direct',
      social: 'Social',
      referral: 'Referral',
      'Organic Search': 'Organic Search',
      Direct: 'Direct',
      Referral: 'Referral',
      Organic: 'Organic',
      Unassigned: 'Unassigned',
    };
    return labels[source] ?? source;
  }
}