import { Component, OnInit, computed, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {
  TalentService,
  TalentProfile,
  TalentPayload,
  GenderType,
} from '../../services/talent.service';
import { PhotoUploaderComponent } from '../../../../shared/components/photo-uploader/photo-uploader.component';

@Component({
  selector: 'app-talent-page',
  standalone: true,
  imports: [CommonModule, FormsModule, PhotoUploaderComponent],
  styleUrl: './talent-page.css',
  template: `
    <div class="p-6 max-w-7xl mx-auto space-y-6">
      <!-- Top Mode Switcher Tabs -->
      <div class="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 pb-4">
        <div class="flex gap-2">
          <button
            type="button"
            (click)="activeTab.set('directory')"
            [class]="
              activeTab() === 'directory'
                ? 'px-4 py-2 rounded-lg bg-slate-900 text-white font-medium text-sm'
                : 'px-4 py-2 rounded-lg bg-slate-100 text-slate-700 font-medium text-sm hover:bg-slate-200'
            "
          >
            Talent Directory ({{ filteredTalents().length }})
          </button>
          <button
            type="button"
            (click)="openMyDashboard()"
            [class]="
              activeTab() === 'dashboard'
                ? 'px-4 py-2 rounded-lg bg-amber-500 text-slate-950 font-semibold text-sm'
                : 'px-4 py-2 rounded-lg bg-slate-100 text-slate-700 font-medium text-sm hover:bg-slate-200'
            "
          >
            My Talent Profile & Dashboard
          </button>
        </div>
      </div>

      <!-- ========================================================= -->
      <!-- TAB 1: TALENT DIRECTORY                                   -->
      <!-- ========================================================= -->
      @if (activeTab() === 'directory') {
        <!-- Filter Bar -->
        <div class="grid grid-cols-1 sm:grid-cols-4 gap-3 bg-white p-4 rounded-xl border border-slate-200">
          <input
            type="text"
            [ngModel]="searchQuery()"
            (ngModelChange)="searchQuery.set($event)"
            placeholder="Search name, skill, or language..."
            class="px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
          <select
            [ngModel]="selectedDistrict()"
            (ngModelChange)="selectedDistrict.set($event)"
            class="px-3 py-2 border border-slate-300 rounded-lg text-sm"
          >
            <option value="">All Districts</option>
            @for (d of districts; track d) {
              <option [value]="d">{{ d }}</option>
            }
          </select>
          <select
            [ngModel]="selectedGender()"
            (ngModelChange)="selectedGender.set($event)"
            class="px-3 py-2 border border-slate-300 rounded-lg text-sm"
          >
            <option value="">All Genders</option>
            <option value="Male">Male</option>
            <option value="Female">Female</option>
            <option value="Non-Binary">Non-Binary</option>
            <option value="Other">Other</option>
          </select>
          <button
            type="button"
            (click)="resetFilters()"
            class="px-4 py-2 rounded-lg border border-slate-300 text-slate-700 text-sm hover:bg-slate-50"
          >
            Reset Filters
          </button>
        </div>

        @if (loadingDirectory()) {
          <div class="text-center py-12 text-slate-500">Loading Sri Lankan talent directory...</div>
        } @else if (filteredTalents().length === 0) {
          <div class="text-center py-12 bg-white rounded-xl border border-slate-200 text-slate-500">
            No talent profiles match your filters.
          </div>
        } @else {
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            @for (talent of filteredTalents(); track talent.id) {
              <div class="bg-white border border-slate-200 rounded-xl overflow-hidden shadow-sm hover:shadow-md transition flex flex-col">
                <div class="relative h-52 bg-slate-100">
                  <img
                    [src]="getPrimaryPhotoUrl(talent)"
                    [alt]="talent.stage_name"
                    (error)="onImgError($event, talent)"
                    class="w-full h-full object-cover"
                  />
                  @if (talent.is_verified) {
                    <span class="absolute top-3 right-3 px-2.5 py-1 text-xs font-semibold bg-emerald-600 text-white rounded-full">
                      Verified
                    </span>
                  }
                </div>

                <div class="p-4 flex-1 flex flex-col justify-between space-y-3">
                  <div>
                    <div class="flex items-center justify-between">
                      <h3 class="font-bold text-lg text-slate-900">{{ talent.stage_name }}</h3>
                      <span class="text-xs font-medium px-2 py-0.5 rounded bg-slate-100 text-slate-700">
                        {{ talent.gender }} · {{ talent.age_min }}–{{ talent.age_max }} yrs
                      </span>
                    </div>
                    <p class="text-sm text-slate-500 mt-0.5">
                      {{ talent.district }} · {{ talent.experience_years }} yrs exp.
                    </p>
                    <p class="text-sm text-slate-600 mt-2 line-clamp-2">
                      {{ talent.bio || 'No biography added yet.' }}
                    </p>
                  </div>

                  <div class="space-y-3">
                    <div class="flex flex-wrap gap-1.5">
                      @for (skill of talent.skills.slice(0, 3); track skill) {
                        <span class="px-2 py-0.5 text-xs bg-amber-50 text-amber-800 border border-amber-200 rounded">
                          {{ skill }}
                        </span>
                      }
                    </div>
                    <button
                      type="button"
                      (click)="selectedTalent.set(talent)"
                      class="w-full py-2 rounded-lg bg-slate-900 text-white text-sm font-medium hover:bg-slate-800"
                    >
                      View Full Profile
                    </button>
                  </div>
                </div>
              </div>
            }
          </div>
        }
      }

      <!-- ========================================================= -->
      <!-- TAB 2: MY TALENT DASHBOARD & REGISTRATION / EDIT FORM     -->
      <!-- ========================================================= -->
      @if (activeTab() === 'dashboard') {
        <div class="space-y-6">
          @if (myProfile()) {
            <!-- Profile Completion Progress Card -->
            <div class="bg-white p-5 rounded-xl border border-slate-200 space-y-3">
              <div class="flex items-center justify-between">
                <div>
                  <h2 class="text-lg font-bold text-slate-900">
                    Welcome back, {{ myProfile()!.stage_name }}
                  </h2>
                  <p class="text-sm text-slate-500">
                    Keep your profile at 100% so casting directors can discover you in AI Casting searches.
                  </p>
                </div>
                <span class="text-lg font-bold text-amber-600">
                  {{ myProfile()!.profile_completion }}% Complete
                </span>
              </div>
              <div class="w-full h-3 bg-slate-100 rounded-full overflow-hidden">
                <div
                  class="h-full bg-amber-500 transition-all"
                  [style.width.%]="myProfile()!.profile_completion"
                ></div>
              </div>
            </div>

            <!-- Reusable Portfolio Photo Uploader -->
            <app-photo-uploader entityType="talent" [entityId]="myProfile()!.id" />
          }

          <!-- Registration / Edit Form -->
          <form
            (ngSubmit)="saveProfile()"
            class="bg-white p-6 rounded-xl border border-slate-200 space-y-5"
          >
            <h3 class="text-lg font-bold text-slate-900">
              {{ myProfile() ? 'Edit Talent Profile' : 'Register Your Talent Profile' }}
            </h3>

            @if (formSuccess()) {
              <div class="p-3 rounded-lg bg-emerald-50 text-emerald-800 text-sm border border-emerald-200">
                {{ formSuccess() }}
              </div>
            }
            @if (formError()) {
              <div class="p-3 rounded-lg bg-red-50 text-red-700 text-sm border border-red-200">
                {{ formError() }}
              </div>
            }

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Stage Name *</label>
                <input
                  type="text"
                  [(ngModel)]="formModel.stage_name"
                  name="stage_name"
                  required
                  class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>

              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Gender *</label>
                <select
                  [(ngModel)]="formModel.gender"
                  name="gender"
                  class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                >
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                  <option value="Non-Binary">Non-Binary</option>
                  <option value="Other">Other</option>
                </select>
              </div>

              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Playable Min Age *</label>
                <input
                  type="number"
                  [(ngModel)]="formModel.age_min"
                  name="age_min"
                  min="1"
                  max="100"
                  required
                  class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>

              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Playable Max Age *</label>
                <input
                  type="number"
                  [(ngModel)]="formModel.age_max"
                  name="age_max"
                  min="1"
                  max="100"
                  required
                  class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>

              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">District *</label>
                <select
                  [(ngModel)]="formModel.district"
                  name="district"
                  class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                >
                  @for (d of districts; track d) {
                    <option [value]="d">{{ d }}</option>
                  }
                </select>
              </div>

              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Height (cm)</label>
                <input
                  type="number"
                  step="0.1"
                  [(ngModel)]="formModel.height_cm"
                  name="height_cm"
                  class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>

              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">
                  Languages (comma-separated) *
                </label>
                <input
                  type="text"
                  [(ngModel)]="languagesInput"
                  name="languages"
                  placeholder="Sinhala, English, Tamil"
                  required
                  class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>

              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">
                  Skills (comma-separated) *
                </label>
                <input
                  type="text"
                  [(ngModel)]="skillsInput"
                  name="skills"
                  placeholder="Method Acting, Kandyan Dance, Stunts"
                  required
                  class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>

              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Experience (Years)</label>
                <input
                  type="number"
                  [(ngModel)]="formModel.experience_years"
                  name="experience_years"
                  min="0"
                  class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>

              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">Public Contact Phone (PDPA Optional)</label>
                <input
                  type="text"
                  [(ngModel)]="formModel.public_phone"
                  name="public_phone"
                  placeholder="+94771234567"
                  class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>
            </div>

            <div>
              <label class="block text-sm font-medium text-slate-700 mb-1">Biography</label>
              <textarea
                rows="3"
                [(ngModel)]="formModel.bio"
                name="bio"
                class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
              ></textarea>
            </div>

            <div>
              <label class="block text-sm font-medium text-slate-700 mb-1">Past Work & Credits</label>
              <textarea
                rows="3"
                [(ngModel)]="formModel.past_work"
                name="past_work"
                class="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
              ></textarea>
            </div>

            <button
              type="submit"
              [disabled]="saving()"
              class="px-6 py-2.5 rounded-lg bg-amber-500 text-slate-950 font-semibold text-sm hover:bg-amber-400"
            >
              {{ saving() ? 'Saving...' : myProfile() ? 'Update Profile' : 'Create Profile' }}
            </button>
          </form>
        </div>
      }

      <!-- ========================================================= -->
      <!-- TALENT DETAIL MODAL                                       -->
      <!-- ========================================================= -->
      @if (selectedTalent()) {
        <div class="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
          <div class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto p-6 space-y-5">
            <div class="flex items-start justify-between">
              <div>
                <h2 class="text-2xl font-bold text-slate-900">{{ selectedTalent()!.stage_name }}</h2>
                <p class="text-sm text-slate-500">
                  {{ selectedTalent()!.gender }} · Playable Age {{ selectedTalent()!.age_min }}–{{ selectedTalent()!.age_max }} ·
                  {{ selectedTalent()!.district }}
                  @if (selectedTalent()!.height_cm) {
                    · {{ selectedTalent()!.height_cm }} cm
                  }
                </p>
              </div>
              <button
                type="button"
                (click)="selectedTalent.set(null)"
                class="px-3 py-1 rounded-lg bg-slate-100 text-slate-700 text-sm hover:bg-slate-200"
              >
                Close
              </button>
            </div>

            <!-- Photo Strip -->
            @if (selectedTalent()!.photos.length > 0) {
              <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
                @for (p of selectedTalent()!.photos; track p.id) {
                  <img
                    [src]="resolvePhotoUrl(p.file_url)"
                    [alt]="selectedTalent()!.stage_name"
                    class="w-full h-40 object-cover rounded-lg border"
                  />
                }
              </div>
            }

            <div class="space-y-2">
              <h4 class="font-semibold text-slate-800 text-sm">Languages</h4>
              <div class="flex flex-wrap gap-1.5">
                @for (lang of selectedTalent()!.languages; track lang) {
                  <span class="px-2.5 py-1 text-xs bg-slate-100 text-slate-800 rounded-full">{{ lang }}</span>
                }
              </div>
            </div>

            <div class="space-y-2">
              <h4 class="font-semibold text-slate-800 text-sm">Skills</h4>
              <div class="flex flex-wrap gap-1.5">
                @for (skill of selectedTalent()!.skills; track skill) {
                  <span class="px-2.5 py-1 text-xs bg-amber-50 text-amber-800 border border-amber-200 rounded-full">
                    {{ skill }}
                  </span>
                }
              </div>
            </div>

            <div>
              <h4 class="font-semibold text-slate-800 text-sm">Biography</h4>
              <p class="text-sm text-slate-600 mt-1">{{ selectedTalent()!.bio || 'No biography provided.' }}</p>
            </div>

            <div>
              <h4 class="font-semibold text-slate-800 text-sm">Past Work & Credits</h4>
              <p class="text-sm text-slate-600 mt-1">{{ selectedTalent()!.past_work || 'No past credits listed.' }}</p>
            </div>

            <div class="p-3 rounded-lg bg-slate-50 border border-slate-200 text-sm">
              <span class="font-semibold text-slate-800">Direct Contact: </span>
              @if (selectedTalent()!.public_email || selectedTalent()!.public_phone) {
                <span class="text-slate-700">
                  {{ selectedTalent()!.public_email }} {{ selectedTalent()!.public_phone }}
                </span>
              } @else {
                <span class="text-slate-500">Protected under PDPA (Available to verified directors/admins)</span>
              }
            </div>
          </div>
        </div>
      }
    </div>
  `,
})
export class TalentPage implements OnInit {
  private talentService = inject(TalentService);

  activeTab = signal<'directory' | 'dashboard'>('directory');
  talents = signal<TalentProfile[]>([]);
  myProfile = signal<TalentProfile | null>(null);
  selectedTalent = signal<TalentProfile | null>(null);

  loadingDirectory = signal(false);
  saving = signal(false);
  formSuccess = signal<string | null>(null);
  formError = signal<string | null>(null);

  searchQuery = signal('');
  selectedDistrict = signal('');
  selectedGender = signal('');

  readonly districts = [
    'Colombo', 'Gampaha', 'Kalutara', 'Kandy', 'Galle', 'Matara',
    'Kurunegala', 'Negombo', 'Anuradhapura', 'Jaffna', 'Batticaloa',
    'Nuwara Eliya', 'Ratnapura', 'Badulla', 'Matale',
  ];

  formModel: TalentPayload = {
    stage_name: '',
    gender: 'Male' as GenderType,
    age_min: 20,
    age_max: 30,
    height_cm: 170,
    district: 'Colombo',
    languages: ['Sinhala', 'English'],
    skills: ['Method Acting'],
    bio: '',
    experience_years: 1,
    past_work: '',
    public_email: null,
    public_phone: null,
  };
  languagesInput = 'Sinhala, English';
  skillsInput = 'Method Acting';

  filteredTalents = computed(() => {
    const q = this.searchQuery().trim().toLowerCase();
    const dist = this.selectedDistrict();
    const gen = this.selectedGender();

    return this.talents().filter((t) => {
      if (dist && t.district !== dist) return false;
      if (gen && t.gender !== gen) return false;
      if (!q) return true;
      return (
        t.stage_name.toLowerCase().includes(q) ||
        t.district.toLowerCase().includes(q) ||
        t.skills.some((s) => s.toLowerCase().includes(q)) ||
        t.languages.some((l) => l.toLowerCase().includes(q))
      );
    });
  });

  ngOnInit(): void {
    this.loadDirectory();
  }

  loadDirectory(): void {
    this.loadingDirectory.set(true);
    this.talentService.listTalents().subscribe({
      next: (data) => {
        this.talents.set(data);
        this.loadingDirectory.set(false);
      },
      error: () => this.loadingDirectory.set(false),
    });
  }

  openMyDashboard(): void {
    this.activeTab.set('dashboard');
    this.talentService.getMyProfile().subscribe({
      next: (profile) => {
        this.myProfile.set(profile);
        this.formModel = {
          stage_name: profile.stage_name,
          gender: profile.gender,
          age_min: profile.age_min,
          age_max: profile.age_max,
          height_cm: profile.height_cm,
          district: profile.district,
          languages: profile.languages,
          skills: profile.skills,
          bio: profile.bio,
          experience_years: profile.experience_years,
          past_work: profile.past_work,
          public_email: profile.public_email,
          public_phone: profile.public_phone,
        };
        this.languagesInput = profile.languages.join(', ');
        this.skillsInput = profile.skills.join(', ');
      },
      error: () => this.myProfile.set(null),
    });
  }

  saveProfile(): void {
    this.saving.set(true);
    this.formSuccess.set(null);
    this.formError.set(null);

    const payload: TalentPayload = {
      ...this.formModel,
      languages: this.languagesInput.split(',').map((s) => s.trim()).filter(Boolean),
      skills: this.skillsInput.split(',').map((s) => s.trim()).filter(Boolean),
    };

    const request$ = this.myProfile()
      ? this.talentService.updateMyProfile(payload)
      : this.talentService.createMyProfile(payload);

    request$.subscribe({
      next: (updated) => {
        this.myProfile.set(updated);
        this.saving.set(false);
        this.formSuccess.set('Talent profile saved successfully!');
        this.loadDirectory();
      },
      error: (err) => {
        this.saving.set(false);
        this.formError.set(err?.error?.detail || 'Failed to save profile.');
      },
    });
  }

  resetFilters(): void {
    this.searchQuery.set('');
    this.selectedDistrict.set('');
    this.selectedGender.set('');
  }

  resolvePhotoUrl(url: string): string {
    return url.startsWith('http') ? url : `http://localhost:8000${url}`;
  }

  private buildMonogramDataUrl(name: string): string {
    const initials = name.split(' ').map((n) => n[0]).join('').slice(0, 2).toUpperCase();
    const canvas = document.createElement('canvas');
    canvas.width = 400;
    canvas.height = 300;
    const ctx = canvas.getContext('2d')!;
    ctx.fillStyle = '#1e293b';
    ctx.fillRect(0, 0, 400, 300);
    ctx.fillStyle = '#f59e0b';
    ctx.font = 'bold 84px Arial, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(initials, 200, 155);
    return canvas.toDataURL('image/png');
  }

  getPrimaryPhotoUrl(talent: TalentProfile): string {
    const primary = talent.photos.find((p) => p.is_primary) || talent.photos[0];
    if (primary && !primary.file_url.includes('ui-avatars.com')) {
      return this.resolvePhotoUrl(primary.file_url);
    }
    return this.buildMonogramDataUrl(talent.stage_name);
  }

  onImgError(event: Event, talent: TalentProfile): void {
    const img = event.target as HTMLImageElement;
    img.src = this.buildMonogramDataUrl(talent.stage_name);
  }
}