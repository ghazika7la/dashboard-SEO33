import { Injectable } from '@angular/core';

export type SortKey = 'date' | 'visitors' | 'pageViews' | 'sessions' | 'bounceRate';
export type SortDirection = 'asc' | 'desc';

export interface TrafficRow {
  date: string;
  page: string;
  source: 'organic' | 'direct' | 'social' | 'referral';
  visitors: number;
  pageViews: number;
  sessions: number;
  bounceRate: number;
}

export interface DashboardFilters {
  startDate: string;
  endDate: string;
  pageQuery: string;
  source: '' | TrafficRow['source'];
}

export interface DashboardViewModel {
  rows: TrafficRow[];
  cards: {
    visitors: number;
    pageViews: number;
    sessions: number;
    bounceRate: number;
  };
  timeSeries: Array<{ date: string; visitors: number; pageViews: number; sessions: number }>;
  topPages: Array<{ page: string; visitors: number; pageViews: number; sessions: number }>;
  sources: Array<{ source: TrafficRow['source']; visitors: number; pageViews: number; sessions: number }>;
}

@Injectable({ providedIn: 'root' })
export class DashboardDataService {
  readonly sourceOptions: Array<{ value: DashboardFilters['source']; label: string }> = [
    { value: '', label: 'Toutes les sources' },
    { value: 'organic', label: 'Organic' },
    { value: 'direct', label: 'Direct' },
    { value: 'social', label: 'Social' },
    { value: 'referral', label: 'Referral' },
  ];

  private readonly data = this.generateMockData();

  query(filters: DashboardFilters, sortKey: SortKey, sortDirection: SortDirection): DashboardViewModel {
    const filtered = this.data.filter((row) => {
      if (filters.startDate && row.date < filters.startDate) {
        return false;
      }
      if (filters.endDate && row.date > filters.endDate) {
        return false;
      }
      if (filters.source && row.source !== filters.source) {
        return false;
      }
      if (filters.pageQuery && !row.page.toLowerCase().includes(filters.pageQuery.toLowerCase())) {
        return false;
      }
      return true;
    });

    const sortedRows = [...filtered].sort((a, b) => {
      const left = a[sortKey];
      const right = b[sortKey];

      if (typeof left === 'string' && typeof right === 'string') {
        return sortDirection === 'asc' ? left.localeCompare(right) : right.localeCompare(left);
      }

      const leftValue = Number(left);
      const rightValue = Number(right);
      return sortDirection === 'asc' ? leftValue - rightValue : rightValue - leftValue;
    });

    const cards = {
      visitors: sortedRows.reduce((sum, row) => sum + row.visitors, 0),
      pageViews: sortedRows.reduce((sum, row) => sum + row.pageViews, 0),
      sessions: sortedRows.reduce((sum, row) => sum + row.sessions, 0),
      bounceRate: sortedRows.length
        ? Math.round((sortedRows.reduce((sum, row) => sum + row.bounceRate, 0) / sortedRows.length) * 100) / 100
        : 0,
    };

    const groupedByDate = new Map<string, { visitors: number; pageViews: number; sessions: number }>();
    sortedRows.forEach((row) => {
      const current = groupedByDate.get(row.date) ?? { visitors: 0, pageViews: 0, sessions: 0 };
      current.visitors += row.visitors;
      current.pageViews += row.pageViews;
      current.sessions += row.sessions;
      groupedByDate.set(row.date, current);
    });

    const groupedByPage = new Map<string, { visitors: number; pageViews: number; sessions: number }>();
    sortedRows.forEach((row) => {
      const current = groupedByPage.get(row.page) ?? { visitors: 0, pageViews: 0, sessions: 0 };
      current.visitors += row.visitors;
      current.pageViews += row.pageViews;
      current.sessions += row.sessions;
      groupedByPage.set(row.page, current);
    });

    const groupedBySource = new Map<TrafficRow['source'], { visitors: number; pageViews: number; sessions: number }>();
    sortedRows.forEach((row) => {
      const current = groupedBySource.get(row.source) ?? { visitors: 0, pageViews: 0, sessions: 0 };
      current.visitors += row.visitors;
      current.pageViews += row.pageViews;
      current.sessions += row.sessions;
      groupedBySource.set(row.source, current);
    });

    const timeSeries = Array.from(groupedByDate.entries())
      .sort(([leftDate], [rightDate]) => leftDate.localeCompare(rightDate))
      .map(([date, values]) => ({ date, ...values }));

    const topPages = Array.from(groupedByPage.entries())
      .map(([page, values]) => ({ page, ...values }))
      .sort((a, b) => b.pageViews - a.pageViews)
      .slice(0, 8);

    const sources = Array.from(groupedBySource.entries())
      .map(([source, values]) => ({ source, ...values }))
      .sort((a, b) => b.sessions - a.sessions);

    return {
      rows: sortedRows,
      cards,
      timeSeries,
      topPages,
      sources,
    };
  }

  private generateMockData(): TrafficRow[] {
    const dates = [
      '2026-03-01',
      '2026-03-02',
      '2026-03-03',
      '2026-03-04',
      '2026-03-05',
      '2026-03-06',
      '2026-03-07',
      '2026-03-08',
      '2026-03-09',
      '2026-03-10',
      '2026-03-11',
      '2026-03-12',
      '2026-03-13',
      '2026-03-14',
    ];

    const pages = ['/home', '/pricing', '/blog/seo-guide', '/blog/analytics', '/contact', '/signup'];
    const sources: Array<TrafficRow['source']> = ['organic', 'direct', 'social', 'referral'];

    const rows: TrafficRow[] = [];
    dates.forEach((date, dateIndex) => {
      pages.forEach((page, pageIndex) => {
        sources.forEach((source, sourceIndex) => {
          const visitors = 35 + (dateIndex + 1) * 6 + (pageIndex + 2) * 9 + sourceIndex * 7;
          const sessions = Math.round(visitors * (1.05 + sourceIndex * 0.03));
          const pageViews = Math.round(sessions * (1.25 + pageIndex * 0.04));
          const bounceRate = Math.round((32 + pageIndex * 3 + sourceIndex * 2 + (dateIndex % 5) * 1.4) * 10) / 10;

          rows.push({
            date,
            page,
            source,
            visitors,
            sessions,
            pageViews,
            bounceRate,
          });
        });
      });
    });

    return rows;
  }
}