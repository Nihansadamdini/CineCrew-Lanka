import { HttpInterceptorFn, HttpErrorResponse } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { catchError, throwError } from 'rxjs';
import { AuthStateService } from '../services/auth-state.service';

export const jwtInterceptor: HttpInterceptorFn = (req, next) => {
    const authState = inject(AuthStateService);
    const router = inject(Router);
    const token = authState.getToken();

    const authReq = token
      ? req.clone({ setHeaders: { Authorization: `Bearer ${token}` } })
      : req;

    return next(authReq).pipe(
        catchError((error: HttpErrorResponse) => {
            if (error.status === 401) {
                authState.clearSession();
                router.navigate(['/auth/login']);
            }
            return throwError(() => error);
        })
    );
};