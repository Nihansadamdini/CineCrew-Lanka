import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { PhotoItem } from '../../../shared/services/photo-upload.service';

export type GenderType = 'Male' | 'Female' | 'Non-Binary' | 'Other';

export interface TalentProfile {
  id: number;
  user_id: number;
  stage_name: string;
  gender: GenderType;
  age_min: number;
  age_max: number;
  height_cm?: number | null;
  district: string;
  languages: string[];
  skills: string[];
  bio?: string | null;
  experience_years: number;
  past_work?: string | null;
  public_email?: string | null;
  public_phone?: string | null;
  profile_completion: number;
  is_verified: boolean;
  is_active: boolean;
  photos: PhotoItem[];
  created_at: string;
  updated_at: string;
}

export interface TalentPayload {
  stage_name: string;
  gender: GenderType;
  age_min: number;
  age_max: number;
  height_cm?: number | null;
  district: string;
  languages: string[];
  skills: string[];
  bio?: string | null;
  experience_years: number;
  past_work?: string | null;
  public_email?: string | null;
  public_phone?: string | null;
}

@Injectable({ providedIn: 'root' })
export class TalentService {
  private http = inject(HttpClient);
  private readonly baseUrl = 'http://localhost:8000/api/v1/talents';

  listTalents(filters?: { district?: string; gender?: string }): Observable<TalentProfile[]> {
    let params = new HttpParams().set('limit', '100');
    if (filters?.district) params = params.set('district', filters.district);
    if (filters?.gender) params = params.set('gender', filters.gender);
    return this.http.get<TalentProfile[]>(`${this.baseUrl}/`, { params });
  }

  getTalentById(id: number): Observable<TalentProfile> {
    return this.http.get<TalentProfile>(`${this.baseUrl}/${id}`);
  }

  getMyProfile(): Observable<TalentProfile> {
    return this.http.get<TalentProfile>(`${this.baseUrl}/me`);
  }

  createMyProfile(payload: TalentPayload): Observable<TalentProfile> {
    return this.http.post<TalentProfile>(`${this.baseUrl}/`, payload);
  }

  updateMyProfile(payload: Partial<TalentPayload> & { is_active?: boolean }): Observable<TalentProfile> {
    return this.http.put<TalentProfile>(`${this.baseUrl}/me`, payload);
  }
}