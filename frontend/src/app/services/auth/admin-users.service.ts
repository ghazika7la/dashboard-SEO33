import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface AdminUser {
  id: number;
  username: string;
  email: string;
  is_staff: boolean;
  is_superuser: boolean;
  full_name: string;
}

export interface AdminUserUpdatePayload {
  full_name?: string;
  password?: string;
}

@Injectable({ providedIn: 'root' })
export class AdminUsersService {
  private readonly apiUrl = 'http://localhost:8000/api/admin/users';

  constructor(private readonly http: HttpClient) {}

  getUsers(): Observable<AdminUser[]> {
    return this.http.get<AdminUser[]>(`${this.apiUrl}/`);
  }

  updateUser(userId: number, payload: AdminUserUpdatePayload): Observable<AdminUser> {
    return this.http.patch<AdminUser>(`${this.apiUrl}/${userId}/`, payload);
  }
}
