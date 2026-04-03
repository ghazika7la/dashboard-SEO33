import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { Observable, of, throwError } from 'rxjs';
import { catchError, map, switchMap, tap } from 'rxjs/operators';

interface UserSession {
  username: string;
  email?: string;
  isSuperuser?: boolean;
  access: string;
  refresh: string;
  expiresAt: number;
}

interface JwtResponse {
  access: string;
  refresh: string;
}

interface RegisterResponse {
  username: string;
  access?: string;
  refresh?: string;
  is_superuser?: boolean;
}

export interface CurrentUser {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  is_staff: boolean;
  is_superuser: boolean;
}

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly sessionKey = 'dashboard.session';
  private readonly apiUrl = 'http://localhost:8000/api';

  constructor(
    private readonly http: HttpClient,
    private readonly router: Router,
  ) {}

  login(username: string, password: string): Observable<boolean> {
    return this.http.post<JwtResponse>(`${this.apiUrl}/auth/login/`, {
      username: username.trim(),
      password,
    }).pipe(
      tap((response) => {
        this.persistSession(username.trim(), response.access, response.refresh);
      }),
      map(() => true),
      catchError((error) => {
        const message = error?.error?.detail ?? 'Invalid credentials';
        return throwError(() => new Error(message));
      })
    );
  }

  register(name: string, email: string, password: string): Observable<boolean> {
    return this.http
      .post<RegisterResponse>(`${this.apiUrl}/auth/register/`, {
        name: name.trim(),
        email: email.trim().toLowerCase(),
        password,
      })
      .pipe(
        switchMap((response) => {
          if (response.access && response.refresh) {
            this.persistSession(
              response.username,
              response.access,
              response.refresh,
              email.trim().toLowerCase(),
              response.is_superuser ?? false,
            );
            return of(true);
          }
          return this.login(response.username, password);
        }),
        catchError((error) => {
          const message =
            error?.error?.detail ??
            error?.error?.message ??
            (error?.status === 0 ? 'Backend indisponible. Demarrez Django sur http://localhost:8000.' : 'Registration failed');
          return throwError(() => new Error(message));
        })
      );
  }

  logout(): void {
    localStorage.removeItem(this.sessionKey);
    void this.router.navigate(['/login']);
  }

  isAuthenticated(): boolean {
    const session = this.getSession();
    if (!session) {
      return false;
    }
    return Date.now() < session.expiresAt;
  }

  getToken(): string | null {
    const session = this.getSession();
    return session?.access ?? null;
  }

  currentUserName(): string {
    const session = this.getSession();
    return session?.username ?? 'Utilisateur';
  }

  isSuperuser(): boolean {
    const session = this.getSession();
    return session?.isSuperuser ?? false;
  }

  fetchCurrentUser(): Observable<CurrentUser> {
    return this.http.get<CurrentUser>(`${this.apiUrl}/auth/me/`).pipe(
      tap((user) => {
        const session = this.getSession();
        if (!session) {
          return;
        }
        this.persistSession(session.username, session.access, session.refresh, user.email, user.is_superuser, session.expiresAt);
      })
    );
  }

  private getSession(): UserSession | null {
    const raw = localStorage.getItem(this.sessionKey);
    if (!raw) {
      return null;
    }
    try {
      return JSON.parse(raw) as UserSession;
    } catch {
      return null;
    }
  }

  private persistSession(
    username: string,
    access: string,
    refresh: string,
    email?: string,
    isSuperuser = false,
    expiresAt?: number,
  ): void {
    const session: UserSession = {
      username,
      email,
      isSuperuser,
      access,
      refresh,
      expiresAt: expiresAt ?? Date.now() + 1000 * 60 * 60 * 8,
    };
    localStorage.setItem(this.sessionKey, JSON.stringify(session));
  }
}
