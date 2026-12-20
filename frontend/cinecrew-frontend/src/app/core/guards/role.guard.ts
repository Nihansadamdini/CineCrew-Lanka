import { CanActivateFn, Router } from '@angular/router';
import { inject } from '@angular/core';
import { AuthStateService, UserRole } from '../services/auth-state.service';

export const roleGuard = (allowedRoles: UserRole[]): CanActivateFn => {
    return () => {
        const authState = inject(AuthStateService);
        const router = inject(Router);

        if (authState.hasRole(allowedRoles)) {
            return true;
        }
        return router.createUrlTree(['/talents']);
    };
};