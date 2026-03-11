import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BaseChartDirective } from 'ng2-charts';

import {
  DashboardApiService,
  DashboardOverviewResponse,
  Recommendation,
} from './services/dashboard-api.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule, BaseChartDirective],
  templateUrl: './app.component.html',
  styleUrl: './app.component.scss'
})
export class AppComponent {
  username = 'admin';
  password = 'admin123';
  token = '';
  loginError = '';

  loading = false;
  generating = false;

  filters = {
    start_date: '',
    end_date: '',
    page: '',
    source: '',
  };

  cards = {
    sessions: 0,
    users: 0,
    page_views: 0,
    avg_bounce_rate: 0,
  };

  topPages: DashboardOverviewResponse['top_pages'] = [];
  topKeywords: DashboardOverviewResponse['top_keywords'] = [];
  recommendations: Recommendation[] = [];
  urlValidationMessage = '';
  urlValidationError = false;

  trafficChartData = {
    labels: [] as string[],
    datasets: [
      { data: [] as number[], label: 'Sessions', borderColor: '#0081a7', backgroundColor: 'rgba(0, 129, 167, 0.2)' },
      { data: [] as number[], label: 'Page Views', borderColor: '#f07167', backgroundColor: 'rgba(240, 113, 103, 0.2)' },
      { data: [] as number[], label: 'Users', borderColor: '#00afb9', backgroundColor: 'rgba(0, 175, 185, 0.2)' },
    ],
  };

  trafficChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
  };

  keywordChartData = {
    labels: [] as string[],
    datasets: [
      {
        data: [] as number[],
        backgroundColor: ['#f4a261', '#2a9d8f', '#264653', '#e9c46a', '#e76f51', '#8ecae6'],
      },
    ],
  };

  constructor(private readonly api: DashboardApiService) {}

  login(): void {
    this.loginError = '';
    this.api.login(this.username, this.password).subscribe({
      next: (res) => {
        this.token = res.access;
        this.loadDashboard();
      },
      error: () => {
        this.loginError = 'Identifiants invalides. Vérifiez votre utilisateur Django.';
      },
    });
  }

  loadDashboard(): void {
    if (!this.token) {
      return;
    }

    this.loading = true;
    this.api.getOverview(this.filters, this.token).subscribe({
      next: (res) => {
        this.cards = res.overview;
        this.topPages = res.top_pages;
        this.topKeywords = res.top_keywords;

        this.trafficChartData.labels = res.time_series.map((row) => row.date);
        this.trafficChartData.datasets[0].data = res.time_series.map((row) => row.sessions);
        this.trafficChartData.datasets[1].data = res.time_series.map((row) => row.page_views);
        this.trafficChartData.datasets[2].data = res.time_series.map((row) => row.users);

        this.keywordChartData.labels = this.topKeywords.slice(0, 6).map((k) => k.keyword);
        this.keywordChartData.datasets[0].data = this.topKeywords.slice(0, 6).map((k) => k.clicks);

        this.loadRecommendations();
      },
      error: () => {
        this.loginError = 'Impossible de charger le dashboard. Vérifiez le backend.';
      },
      complete: () => {
        this.loading = false;
      },
    });
  }

  validatePageInput(): void {
    const value = this.filters.page.trim();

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

  loadRecommendations(): void {
    this.api.getRecommendations(this.token).subscribe((rows) => {
      this.recommendations = rows;
    });
  }

  generateRecommendations(): void {
    this.generating = true;
    this.api.generateRecommendations(this.token).subscribe({
      next: (rows) => {
        this.recommendations = rows;
      },
      complete: () => {
        this.generating = false;
      },
    });
  }

  syncGoogleData(): void {
    this.api.syncGoogle(this.token).subscribe(() => {
      this.loadDashboard();
    });
  }

  logout(): void {
    this.token = '';
    this.recommendations = [];
  }
}
