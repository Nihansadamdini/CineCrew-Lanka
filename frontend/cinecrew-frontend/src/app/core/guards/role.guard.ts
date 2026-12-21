import { CanActivateFn, Router } from '@angular/router';
import { inject } from '@angular/core';
import { AuthStateService, UserRole } from '../services/auth-state.service';
import { homeFor } from '../auth/role-home';

export const roleGuard = (allowedRoles: UserRole[]): CanActivateFn => {
  return () => {
    const authState = inject(AuthStateService);
    const router = inject(Router);

    if (authState.hasRole(allowedRoles)) {
      return true;
    }
    // Wrong role: send the user to their own home page
    return router.createUrlTree([homeFor(authState.currentUser()?.role)]);
  };
};