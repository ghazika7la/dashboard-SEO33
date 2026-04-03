import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { AdminUser, AdminUsersService } from '../../services/auth/admin-users.service';

@Component({
  selector: 'app-users-admin',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, RouterLink],
  templateUrl: './users-admin.component.html',
})
export class UsersAdminComponent implements OnInit {
  users: AdminUser[] = [];
  loading = false;
  errorMessage = '';
  saveMessage = '';
  editingUserId: number | null = null;

  readonly editForm = this.fb.nonNullable.group({
    full_name: ['', [Validators.required, Validators.minLength(2)]],
    password: ['', [Validators.minLength(8)]],
  });

  constructor(
    private readonly fb: FormBuilder,
    private readonly adminUsersService: AdminUsersService,
  ) {}

  ngOnInit(): void {
    this.loadUsers();
  }

  loadUsers(): void {
    this.loading = true;
    this.errorMessage = '';

    this.adminUsersService.getUsers().subscribe({
      next: (users) => {
        this.users = users;
        this.loading = false;
      },
      error: (error) => {
        this.loading = false;
        this.errorMessage = error?.error?.detail ?? 'Impossible de charger les utilisateurs.';
      },
    });
  }

  startEdit(user: AdminUser): void {
    this.editingUserId = user.id;
    this.saveMessage = '';
    this.errorMessage = '';
    this.editForm.setValue({ full_name: user.full_name || user.username, password: '' });
  }

  cancelEdit(): void {
    this.editingUserId = null;
    this.editForm.reset({ full_name: '', password: '' });
  }

  save(user: AdminUser): void {
    if (this.editForm.invalid) {
      this.editForm.markAllAsTouched();
      return;
    }

    const fullName = this.editForm.controls.full_name.value.trim();
    const password = this.editForm.controls.password.value.trim();

    const payload: { full_name: string; password?: string } = {
      full_name: fullName,
    };

    if (password.length > 0) {
      payload.password = password;
    }

    this.errorMessage = '';
    this.saveMessage = '';

    this.adminUsersService.updateUser(user.id, payload).subscribe({
      next: (updated) => {
        this.users = this.users.map((existing) => (existing.id === updated.id ? updated : existing));
        this.saveMessage = `Utilisateur ${updated.username} mis a jour.`;
        this.cancelEdit();
      },
      error: (error) => {
        this.errorMessage = error?.error?.detail ?? 'La mise a jour a echoue.';
      },
    });
  }
}
