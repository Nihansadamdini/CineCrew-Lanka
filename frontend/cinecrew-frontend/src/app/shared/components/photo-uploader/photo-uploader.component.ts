import { Component, Input, OnInit, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import {
  PhotoUploadService,
  PhotoEntityType,
  PhotoItem,
} from '../../services/photo-upload.service';

@Component({
  selector: 'app-photo-uploader',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="p-4 border border-slate-200 rounded-xl bg-white space-y-4">
      <div class="flex items-center justify-between">
        <h3 class="font-semibold text-slate-800">Portfolio & Gallery Photos</h3>
        <label
          class="cursor-pointer px-4 py-2 rounded-lg bg-amber-500 text-slate-950 font-medium text-sm hover:bg-amber-400"
        >
          {{ uploading() ? 'Uploading...' : '+ Upload Photo' }}
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            class="hidden"
            [disabled]="uploading()"
            (change)="onFileSelected($event)"
          />
        </label>
      </div>

      @if (errorMessage()) {
        <p class="text-sm text-red-600 bg-red-50 p-2 rounded">{{ errorMessage() }}</p>
      }

      @if (photos().length === 0) {
        <p class="text-sm text-slate-500">No photos uploaded yet (JPEG, PNG, or WebP up to 5 MB).</p>
      } @else {
        <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
          @for (photo of photos(); track photo.id) {
            <div class="relative group border rounded-lg overflow-hidden bg-slate-100">
              <img
                [src]="'http://localhost:8000' + photo.file_url"
                [alt]="photo.caption || photo.file_name"
                class="w-full h-32 object-cover"
              />
              @if (photo.is_primary) {
                <span class="absolute top-1.5 left-1.5 px-2 py-0.5 text-xs font-semibold bg-amber-500 text-slate-950 rounded">
                  Primary
                </span>
              }
              <div class="p-1.5 flex justify-between gap-1 bg-white text-xs">
                @if (!photo.is_primary) {
                  <button
                    type="button"
                    (click)="makePrimary(photo.id)"
                    class="text-amber-600 hover:underline"
                  >
                    Set Primary
                  </button>
                }
                <button
                  type="button"
                  (click)="removePhoto(photo.id)"
                  class="text-red-600 hover:underline ml-auto"
                >
                  Delete
                </button>
              </div>
            </div>
          }
        </div>
      }
    </div>
  `,
})
export class PhotoUploaderComponent implements OnInit {
  @Input({ required: true }) entityType!: PhotoEntityType;
  @Input({ required: true }) entityId!: number;

  private photoService = inject(PhotoUploadService);
  photos = signal<PhotoItem[]>([]);
  uploading = signal(false);
  errorMessage = signal<string | null>(null);

  ngOnInit(): void {
    this.loadPhotos();
  }

  loadPhotos(): void {
    this.photoService.getPhotos(this.entityType, this.entityId).subscribe({
      next: (items) => this.photos.set(items),
      error: () => this.errorMessage.set('Could not load photos.'),
    });
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];
    if (!file) return;

    if (file.size > 5 * 1024 * 1024) {
      this.errorMessage.set('File must be smaller than 5 MB.');
      return;
    }

    this.uploading.set(true);
    this.errorMessage.set(null);

    this.photoService.uploadPhoto(this.entityType, this.entityId, file).subscribe({
      next: () => {
        this.uploading.set(false);
        input.value = '';
        this.loadPhotos();
      },
      error: (err) => {
        this.uploading.set(false);
        this.errorMessage.set(err?.error?.detail || 'Upload failed.');
      },
    });
  }

  makePrimary(photoId: number): void {
    this.photoService.setPrimary(photoId).subscribe(() => this.loadPhotos());
  }

  removePhoto(photoId: number): void {
    this.photoService.deletePhoto(photoId).subscribe(() => this.loadPhotos());
  }
}