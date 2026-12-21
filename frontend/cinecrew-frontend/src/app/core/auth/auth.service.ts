import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Router } from '@angular/router';
import { Observable, catchError, finalize, of, tap } from 'rxjs';
import { API_BASE_URL } from '../config/api.config';
import { AuthStateService, AuthUser } from '../services/auth-state.service';
import { LoginRequest, MessageResponse, RegisterRequest, TokenResponse } from './auth.models';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private http = inject(HttpClient);
  private authState = inject(AuthStateService);
  private router = inject(Router);

  private readonly base = `${API_BASE_URL}/auth`;

  login(body: LoginRequest): Observable<TokenResponse> {
    return this.http
      .post<TokenResponse>(`${this.base}/login`, body)
      .pipe(tap((res) => this.authState.setSession(res.access_token, res.user)));
  }

  register(body: RegisterRequest): Observable<AuthUser> {
    return this.http.post<AuthUser>(`${this.base}/register`, body);
  }

  forgotPassword(email: string): Observable<MessageResponse> {
    return this.http.post<MessageResponse>(`${this.base}/forgot-password`, { email });
  }

  resetPassword(token: string, newPassword: string): Observable<MessageResponse> {
    return this.http.post<MessageResponse>(`${this.base}/reset-password`, {
      token,
      new_password: newPassword,
    });
  }

  logout(): void {
    // The backend call is best effort. The token is cleared either way.
    this.http
      .post(`${this.base}/logout`, {})
      .pipe(
        catchError(() => of(null)),
        finalize(() => {
          this.authState.clearSession();
          this.router.navigate(['/auth/login']);
        }),
      )
      .subscribe();
  }
}