import { UserRole } from '../services/auth-state.service';

// Where each role lands after login. Update these when the role dashboards (FR14) are ready.
export const ROLE_HOME: Record<UserRole, string> = {
  director_producer: '/productions',
  team_member: '/productions',
  talent: '/talent',
  service_provider: '/bookings/inbox',
  location_owner: '/bookings/inbox',
  sponsor: '/talent',
  admin: '/talent',
};

export function homeFor(role: UserRole | null | undefined): string {
  return role ? ROLE_HOME[role] : '/auth/login';
}