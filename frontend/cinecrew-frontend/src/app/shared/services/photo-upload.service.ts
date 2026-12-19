import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export type PhotoEntityType = 'talent' | 'vendor' | 'location';

export interface PhotoItem {
  id: number;
  uploaded_by: number;
  entity_type: PhotoEntityType;
  entity_id: number;
  file_url: string;
  file_name: string;
  mime_type: string;
  file_size_bytes: number;
  caption?: string | null;
  is_primary: boolean;
  display_order: number;
  created_at: string;
}

@Injectable({ providedIn: 'root' })
export class PhotoUploadService {
  private http = inject(HttpClient);
  private readonly baseUrl = 'http://localhost:8000/api/v1/photos';

  uploadPhoto(
    entityType: PhotoEntityType,
    entityId: number,
    file: File,
    caption?: string,
    isPrimary = false
  ): Observable<PhotoItem> {
    const formData = new FormData();
    formData.append('entity_type', entityType);
    formData.append('entity_id', String(entityId));
    formData.append('file', file);
    if (caption) formData.append('caption', caption);
    formData.append('is_primary', String(isPrimary));

    return this.http.post<PhotoItem>(`${this.baseUrl}/upload`, formData);
  }

  getPhotos(entityType: PhotoEntityType, entityId: number): Observable<PhotoItem[]> {
    return this.http.get<PhotoItem[]>(`${this.baseUrl}/${entityType}/${entityId}`);
  }

  setPrimary(photoId: number): Observable<PhotoItem> {
    return this.http.patch<PhotoItem>(`${this.baseUrl}/${photoId}/primary`, {});
  }

  deletePhoto(photoId: number): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/${photoId}`);
  }
}