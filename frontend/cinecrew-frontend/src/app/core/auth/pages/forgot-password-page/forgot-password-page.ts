import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { AuthService } from '../../auth.service';
import { errorMessage } from '../../auth-errors';

@Component({
  selector: 'app-forgot-password-page',
  imports: [ReactiveFormsModule, RouterLink],
  styleUrl: '../auth-pages.css',
  template: `
    <div class="auth-page">
      <div class="auth-card">
        <div class="auth-brand">
          <span class="auth-logo">CC</span>
          <h1>Forgot password?</h1>
          <p>We will email you a link to set a new one</p>
        </div>

        @if (sent()) {
          <div class="alert alert-success" role="status">
            If an account with that email exists, a reset link has been sent. The link works for
            30 minutes.
          </div>
        } @else {
          @if (error()) {
            <div class="alert alert-error" role="alert">{{ error() }}</div>
          }

          <form [formGroup]="form" (ngSubmit)="submit()" novalidate>
            <div class="field">
              <label for="email">Email</label>
              <input id="email" type="email" formControlName="email"
                     autocomplete="email" placeholder="you@example.com" />
              @if (emailError()) {
                <span class="field-error">Enter a valid email address</span>
              }
            </div>

            <button class="btn-primary" type="submit" [disabled]="loading()">
              {{ loading() ? 'Sending...' : 'Send reset link' }}
            </button>
          </form>
        }

        <p class="auth-links"><a routerLink="/auth/login">Back to log in</a></p>
      </div>
    </div>
  `,
})
export class ForgotPasswordPage {
  private fb = inject(FormBuilder);
  private auth = inject(AuthService);

  form = this.fb.nonNullable.group({
    email: ['', [Validators.required, Validators.email]],
  });

  loading = signal(false);
  sent = signal(false);
  error = signal<string | null>(null);

  emailError(): boolean {
    const control = this.form.controls.email;
    return control.invalid && (control.touched || control.dirty);
  }

  submit(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    this.loading.set(true);
    this.error.set(null);

    this.auth.forgotPassword(this.form.getRawValue().email.trim()).subscribe({
      next: () => {
        this.sent.set(true);
        this.loading.set(false);
      },
      error: (err) => {
        this.error.set(errorMessage(err));
        this.loading.set(false);
      },
    });
  }
}