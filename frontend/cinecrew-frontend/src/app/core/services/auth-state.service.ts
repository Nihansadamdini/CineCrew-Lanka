import { Injectable, signal, computed } from '@angular/core';

// Must match the role names in the backend (table "roles")
export type UserRole =
  | 'director_producer'
  | 'team_member'
  | 'talent'
  | 'service_provider'
  | 'location_owner'
  | 'sponsor'
  | 'admin';

export interface AuthUser {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active?: boolean;
  is_verified?: boolean;
}

@Injectable({ providedIn: 'root' })
export class AuthStateService {
  private readonly TOKEN_KEY = 'cinecrew_token';
  private readonly USER_KEY = 'cinecrew_user';

  currentUser = signal<AuthUser | null>(this.loadStoredUser());
  isAuthenticated = computed(() => !!this.currentUser() && !!this.getToken());

  getToken(): string | null {
    return localStorage.getItem(this.TOKEN_KEY);
  }

  setSession(token: string, user: AuthUser): void {
    localStorage.setItem(this.TOKEN_KEY, token);
    localStorage.setItem(this.USER_KEY, JSON.stringify(user));
    this.currentUser.set(user);
  }

  clearSession(): void {
    this.wipeStorage();
    this.currentUser.set(null);
  }

  hasRole(allowedRoles: UserRole[]): boolean {
    const user = this.currentUser();
    return !!user && allowedRoles.includes(user.role);
  }

  private wipeStorage(): void {
    localStorage.removeItem(this.TOKEN_KEY);
    localStorage.removeItem(this.USER_KEY);
  }

  // A stored session is used only if the token has not expired yet
  private loadStoredUser(): AuthUser | null {
    const token = localStorage.getItem(this.TOKEN_KEY);
    const raw = localStorage.getItem(this.USER_KEY);

    if (!token || !raw || this.isExpired(token)) {
      this.wipeStorage();
      return null;
    }
    try {
      return JSON.parse(raw) as AuthUser;
    } catch {
      this.wipeStorage();
      return null;
    }
  }

  private isExpired(token: string): boolean {
    try {
      const payload = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')));
      return typeof payload.exp === 'number' && payload.exp * 1000 <= Date.now();
    } catch {
      return true;
    }
  }
}