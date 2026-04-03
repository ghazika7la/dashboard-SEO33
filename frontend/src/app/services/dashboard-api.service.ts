import { HttpClient, HttpHeaders, HttpParams } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

export interface DashboardFilters {
  start_date?: string;
  end_date?: string;
  page?: string;
  source?: string;
}

export interface DashboardOverviewResponse {
  overview: {
    sessions: number;
    users: number;
    page_views: number;
    avg_bounce_rate: number;
  };
  time_series: Array<{ date: string; sessions: number; users: number; page_views: number }>;
  top_pages: Array<{ page_url: string; total_views: number; total_sessions: number }>;
  top_keywords: Array<{ keyword: string; clicks: number; ctr: number; average_position: number }>;
}

export interface TrafficMetricResponse {
  id: number;
  date: string;
  page_url: string;
  source: string;
  sessions: number;
  users: number;
  page_views: number;
  bounce_rate: number;
  average_session_duration: number;
}

export interface Recommendation {
  id: number;
  title: string;
  recommendation: string;
  page_url: string;
  priority: 'high' | 'medium' | 'low';
  confidence: number;
  generated_by: string;
  created_at: string;
}

@Injectable({ providedIn: 'root' })
export class DashboardApiService {
  private readonly apiBase = 'http://localhost:8000/api';

  constructor(private readonly http: HttpClient) {}

  login(username: string, password: string): Observable<{ access: string; refresh: string }> {
    return this.http.post<{ access: string; refresh: string }>(`${this.apiBase}/auth/login/`, {
      username,
      password,
    });
  }

  syncGoogle(token: string): Observable<{ message: string }> {
    return this.http.post<{ message: string }>(`${this.apiBase}/sync/google/`, {}, { headers: this.authHeaders(token) });
  }

  getOverview(filters: DashboardFilters, token: string): Observable<DashboardOverviewResponse> {
    let params = new HttpParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value) {
        params = params.set(key, value);
      }
    });

    return this.http.get<DashboardOverviewResponse>(`${this.apiBase}/dashboard/overview/`, {
      params,
      headers: this.authHeaders(token),
    });
  }

  getTraffic(filters: DashboardFilters, token: string): Observable<TrafficMetricResponse[]> {
    let params = new HttpParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value) {
        params = params.set(key, value);
      }
    });

    return this.http.get<TrafficMetricResponse[]>(`${this.apiBase}/dashboard/traffic/`, {
      params,
      headers: this.authHeaders(token),
    });
  }

  getRecommendations(token: string): Observable<Recommendation[]> {
    return this.http.get<Recommendation[]>(`${this.apiBase}/recommendations/`, {
      headers: this.authHeaders(token),
    });
  }

  generateRecommendations(token: string): Observable<Recommendation[]> {
    return this.http.post<Recommendation[]>(`${this.apiBase}/recommendations/generate/`, {}, {
      headers: this.authHeaders(token),
    });
  }

  private authHeaders(token: string): HttpHeaders {
    return new HttpHeaders({ Authorization: `Bearer ${token}` });
  }
}
