import { AuthUser, UserRole } from '../services/auth-state.service';

// team_member is added by a director and admin is created by the seed script
export type RegisterRole = Exclude<UserRole, 'team_member' | 'admin'>;

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  full_name: string;
  email: string;
  password: string;
  role: RegisterRole;
  consent: boolean;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: AuthUser;
}

export interface MessageResponse {
  message: string;
}