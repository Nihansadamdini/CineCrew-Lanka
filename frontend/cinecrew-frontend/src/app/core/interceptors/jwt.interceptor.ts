import { HttpInterceptorFn, HttpErrorResponse } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';
import { API_BASE_URL } from '../config/api.config';
import { AuthStateService } from '../services/auth-state.service';

export const jwtInterceptor: HttpInterceptorFn = (req, next) => {
  const authState = inject(AuthStateService);
  const router = inject(Router);

  // Only our own backend gets the token
  const isApiCall =
    req.url.startsWith(API_BASE_URL) || req.url.startsWith('http://127.0.0.1:8000');
  const isAuthEndpoint = req.url.includes('/auth/');
  const token = authState.getToken();

  const authReq =
    token && isApiCall ? req.clone({ setHeaders: { Authorization: `Bearer ${token}` } }) : req;

  return next(authReq).pipe(
    catchError((error: HttpErrorResponse) => {
      // Expired or invalid token: log out and go to login (not for wrong-password errors)
      if (error.status === 401 && isApiCall && !isAuthEndpoint && token) {
        const returnUrl = router.url;
        authState.clearSession();
        router.navigate(['/auth/login'], { queryParams: { returnUrl, expired: 1 } });
      }
      return throwError(() => error);
    }),
  );
};