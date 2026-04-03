import { Routes } from '@angular/router';
import { authGuard } from './guards/auth.guard';
import { staffGuard } from './guards/staff.guard';
import { DashboardComponent } from './pages/dashboard/dashboard.component';
import { LoginComponent } from './pages/login/login.component';
import { RegisterComponent } from './pages/register/register.component';
import { UsersAdminComponent } from './pages/users/users-admin.component';

export const routes: Routes = [
	{ path: 'login', component: LoginComponent },
	{ path: 'register', component: RegisterComponent },
	{ path: 'dashboard', component: DashboardComponent, canActivate: [authGuard] },
	{ path: 'admin/users', component: UsersAdminComponent, canActivate: [authGuard, staffGuard] },
	{ path: '', pathMatch: 'full', redirectTo: 'dashboard' },
	{ path: '**', redirectTo: 'dashboard' },
];
