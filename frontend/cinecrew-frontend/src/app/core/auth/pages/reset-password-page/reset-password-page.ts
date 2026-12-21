import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { AuthService } from '../../auth.service';
import { errorMessage } from '../../auth-errors';
import { passwordsMatch, strongPassword } from '../../auth-validators';

@Component({
  selector: 'app-reset-password-page',
  imports: [ReactiveFormsModule, RouterLink],
  styleUrl: '../auth-pages.css',
  template: `
    <div class="auth-page">
      <div class="auth-card">
        <div class="auth-brand">
          <span class="auth-logo">CC</span>
          <h1>Set a new password</h1>
          <p>Choose a password you have not used before</p>
        </div>

        @if (!token) {
          <div class="alert alert-error" role="alert">
            This reset link is not valid. Please request a new one.
          </div>
          <p class="auth-links"><a routerLink="/auth/forgot-password">Request a new link</a></p>
        } @else {
          @if (error()) {
            <div class="alert alert-error" role="alert">{{ error() }}</div>
          }

          <form [formGroup]="form" (ngSubmit)="submit()" novalidate>
            <div class="field">
              <label for="password">New password</label>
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
              <label for="confirm">Confirm new password</label>
              <input id="confirm" [type]="showPassword() ? 'text' : 'password'"
                     formControlName="confirm" autocomplete="new-password" />
              @if (fieldError('confirm'); as msg) {
                <span class="field-error">{{ msg }}</span>
              }
            </div>

            <button class="btn-primary" type="submit" [disabled]="loading()">
              {{ loading() ? 'Saving...' : 'Update password' }}
            </button>
          </form>

          <p class="auth-links"><a routerLink="/auth/login">Back to log in</a></p>
        }
      </div>
    </div>
  `,
})
export class ResetPasswordPage {
  private fb = inject(FormBuilder);
  private auth = inject(AuthService);
  private router = inject(Router);
  private route = inject(ActivatedRoute);

  token = this.route.snapshot.queryParamMap.get('token');

  form = this.fb.nonNullable.group(
    {
      password: ['', [Validators.required, Validators.minLength(8), Validators.maxLength(72), strongPassword]],
      confirm: ['', [Validators.required]],
    },
    { validators: passwordsMatch },
  );

  loading = signal(false);
  error = signal<string | null>(null);
  showPassword = signal(false);

  fieldError(name: 'password' | 'confirm'): string | null {
    const control = this.form.controls[name];
    if (!(control.touched || control.dirty)) {
      return null;
    }
    const e = control.errors;

    if (name === 'password') {
      if (e?.['required']) return 'Enter a new password';
      if (e?.['minlength']) return 'Use at least 8 characters';
      if (e?.['maxlength']) return 'Use at most 72 characters';
      if (e?.['weak']) return 'Include at least one letter and one number';
    } else {
      if (e?.['required']) return 'Confirm your new password';
      if (this.form.hasError('mismatch')) return 'Passwords do not match';
    }
    return null;
  }

  submit(): void {
    if (!this.token) {
      return;
    }
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    this.loading.set(true);
    this.error.set(null);

    this.auth.resetPassword(this.token, this.form.getRawValue().password).subscribe({
      next: () => this.router.navigate(['/auth/login'], { queryParams: { reset: 1 } }),
      error: (err) => {
        this.error.set(errorMessage(err, 'Could not update the password. The link may have expired.'));
        this.loading.set(false);
      },
    });
  }
}