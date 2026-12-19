import { Injectable, signal, computed } from '@angular/core';

export type UserRole = 'talent' | 'director' | 'vendor' | 'location_owner' | 'admin';

export interface AuthUser {
    id: number;
    email: string;
    full_name: string;
    role: UserRole;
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
        localStorage.removeItem(this.TOKEN_KEY);
        localStorage.removeItem(this.USER_KEY);
        this.currentUser.set(null);
    }

    hasRole(allowedRoles: UserRole[]): boolean {
        const user = this.currentUser();
        return !!user && allowedRoles.includes(user.role);
    }

    private loadStoredUser(): AuthUser | null {
        const raw = localStorage.getItem(this.USER_KEY);
        return raw ? (JSON.parse(raw) as AuthUser) : null;
    }
}
