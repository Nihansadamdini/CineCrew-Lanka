import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../auth.service';
import { errorMessage } from '../../auth-errors';
import { passwordsMatch, strongPassword } from '../../auth-validators';
import { RegisterRole } from '../../auth.models';

@Component({
  selector: 'app-register-page',
  imports: [ReactiveFormsModule, RouterLink],
  styleUrl: '../auth-pages.css',
  template: `
    <div class="auth-page">
      <div class="auth-card wide">
        <div class="auth-brand">
          <span class="auth-logo">CC</span>
          <h1>Create your account</h1>
          <p>Join CineCrew Lanka</p>
        </div>

        @if (error()) {
          <div class="alert alert-error" role="alert">{{ error() }}</div>
        }

        <form [formGroup]="form" (ngSubmit)="submit()" novalidate>
          <div class="field">
            <label for="full_name">Full name</label>
            <input id="full_name" type="text" formControlName="full_name" autocomplete="name" />
            @if (fieldError('full_name'); as msg) {
              <span class="field-error">{{ msg }}</span>
            }
          </div>

          <div class="field">
            <label for="email">Email</label>
            <input id="email" type="email" formControlName="email"
                   autocomplete="email" placeholder="you@example.com" />
            @if (fieldError('email'); as msg) {
              <span class="field-error">{{ msg }}</span>
            }
          </div>

          <div class="field">
            <label for="role">I am joining as</label>
            <select id="role" formControlName="role">
              <option value="" disabled>Select your role</option>
              @for (r of roles; track r.value) {
                <option [value]="r.value">{{ r.label }}</option>
              }
            </select>
            <span class="hint">Production team members are added by a director, so they do not register here.</span>
            @if (fieldError('role'); as msg) {
              <span class="field-error">{{ msg }}</span>
            }
          </div>

          <div class="field">
            <label for="password">Password</label>
            <div class="password-wrap">
              <input id="password" [type]="showPassword() ? 'text' : 'password'"
                     formControlName="password" autocomplete="new-password" />
              <button type="button" class="toggle" (click)="showPassword.set(!showPassword())">
                {{ showPassword() ? 'Hide' : 'Show' }}
              </button>
            </div>
            <span class="hint">At least 8 characters, with a letter and a number.</span>
            @if (fieldError('password'); as msg) {
              <span class="field-error">{{ msg }}</span>
            }
          </div>

          <div class="field">
            <label for="confirm">Confirm password</label>
            <input id="confirm" [type]="showPassword() ? 'text' : 'password'"
                   formControlName="confirm" autocomplete="new-password" />
            @if (fieldError('confirm'); as msg) {
              <span class="field-error">{{ msg }}</span>
            }
          </div>

          <div class="field">
            <label class="checkbox">
              <input type="checkbox" formControlName="consent" />
              <span>
                I agree to the privacy policy and allow CineCrew Lanka to store my details
                (Personal Data Protection Act No. 9 of 2022). I can delete my account at any time.
              </span>
            </label>
            @if (fieldError('consent'); as msg) {
              <span class="field-error">{{ msg }}</span>
            }
          </div>

          <button class="btn-primary" type="submit" [disabled]="loading()">
            {{ loading() ? 'Creating account...' : 'Create account' }}
          </button>
        </form>

        <p class="auth-links">
          Already have an account? <a routerLink="/auth/login">Log in</a>
        </p>
      </div>
    </div>
  `,
})
export class RegisterPage {
  private fb = inject(FormBuilder);
  private auth = inject(AuthService);
  private router = inject(Router);

  roles: { value: RegisterRole; label: string }[] = [
    { value: 'director_producer', label: 'Director / Producer' },
    { value: 'talent', label: 'Talent (actor or actress)' },
    { value: 'service_provider', label: 'Service provider (photographer, videographer, makeup artist, costume shop)' },
    { value: 'location_owner', label: 'Location owner' },
    { value: 'sponsor', label: 'Sponsor' },
  ];

  form = this.fb.nonNullable.group(
    {
      full_name: ['', [Validators.required, Validators.minLength(2), Validators.maxLength(150)]],
      email: ['', [Validators.required, Validators.email]],
      role: ['' as RegisterRole | '', [Validators.required]],
      password: ['', [Validators.required, Validators.minLength(8), Validators.maxLength(72), strongPassword]],
      confirm: ['', [Validators.required]],
      consent: [false, [Validators.requiredTrue]],
    },
    { validators: passwordsMatch },
  );

  loading = signal(false);
  error = signal<string | null>(null);
  showPassword = signal(false);

  fieldError(name: 'full_name' | 'email' | 'role' | 'password' | 'confirm' | 'consent'): string | null {
    const control = this.form.controls[name];
    if (!(control.touched || control.dirty)) {
      return null;
    }
    const e = control.errors;

    switch (name) {
      case 'full_name':
        if (e) return 'Enter your full name (at least 2 characters)';
        break;
      case 'email':
        if (e) return 'Enter a valid email address';
        break;
      case 'role':
        if (e) return 'Choose how you will use CineCrew Lanka';
        break;
      case 'password':
        if (e?.['required']) return 'Enter a password';
        if (e?.['minlength']) return 'Use at least 8 characters';
        if (e?.['maxlength']) return 'Use at most 72 characters';
        if (e?.['weak']) return 'Include at least one letter and one number';
        break;
      case 'confirm':
        if (e?.['required']) return 'Confirm your password';
        if (this.form.hasError('mismatch')) return 'Passwords do not match';
        break;
      case 'consent':
        if (e) return 'You must accept the privacy policy to register';
        break;
    }
    return null;
  }

  submit(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    this.loading.set(true);
    this.error.set(null);

    const value = this.form.getRawValue();
    this.auth
      .register({
        full_name: value.full_name.trim(),
        email: value.email.trim(),
        password: value.password,
        role: value.role as RegisterRole,
        consent: value.consent,
      })
      .subscribe({
        next: () => this.router.navigate(['/auth/login'], { queryParams: { registered: 1 } }),
        error: (err) => {
          this.error.set(errorMessage(err, 'Could not create the account. Please try again.'));
          this.loading.set(false);
        },
      });
  }
}