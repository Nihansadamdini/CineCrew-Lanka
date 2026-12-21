import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { AuthService } from '../../auth.service';
import { errorMessage } from '../../auth-errors';
import { homeFor } from '../../role-home';

@Component({
  selector: 'app-login-page',
  imports: [ReactiveFormsModule, RouterLink],
  styleUrl: '../auth-pages.css',
  template: `
    <div class="auth-page">
      <div class="auth-card">
        <div class="auth-brand">
          <span class="auth-logo">CC</span>
          <h1>CineCrew Lanka</h1>
          <p>Log in to your account</p>
        </div>

        @if (info()) {
          <div class="alert alert-success" role="status">{{ info() }}</div>
        }
        @if (error()) {
          <div class="alert alert-error" role="alert">{{ error() }}</div>
        }

        <form [formGroup]="form" (ngSubmit)="submit()" novalidate>
          <div class="field">
            <label for="email">Email</label>
            <input id="email" type="email" formControlName="email"
                   autocomplete="email" placeholder="you@example.com" />
            @if (fieldError('email'); as msg) {
              <span class="field-error">{{ msg }}</span>
            }
          </div>

          <div class="field">
            <label for="password">Password</label>
            <div class="password-wrap">
              <input id="password" [type]="showPassword() ? 'text' : 'password'"
                     formControlName="password" autocomplete="current-password" />
              <button type="button" class="toggle" (click)="showPassword.set(!showPassword())">
                {{ showPassword() ? 'Hide' : 'Show' }}
              </button>
            </div>
            @if (fieldError('password'); as msg) {
              <span class="field-error">{{ msg }}</span>
            }
          </div>

          <div class="link-right">
            <a routerLink="/auth/forgot-password">Forgot password?</a>
          </div>

          <button class="btn-primary" type="submit" [disabled]="loading()">
            {{ loading() ? 'Logging in...' : 'Log in' }}
          </button>
        </form>

        <p class="auth-links">
          New to CineCrew Lanka? <a routerLink="/auth/register">Create an account</a>
        </p>
      </div>
    </div>
  `,
})
export class LoginPage {
  private fb = inject(FormBuilder);
  private auth = inject(AuthService);
  private router = inject(Router);
  private route = inject(ActivatedRoute);

  form = this.fb.nonNullable.group({
    email: ['', [Validators.required, Validators.email]],
    password: ['', [Validators.required]],
  });

  loading = signal(false);
  error = signal<string | null>(null);
  info = signal<string | null>(null);
  showPassword = signal(false);

  constructor() {
    const query = this.route.snapshot.queryParamMap;
    if (query.get('registered')) {
      this.info.set('Account created. You can log in now.');
    } else if (query.get('reset')) {
      this.info.set('Password updated. Please log in with your new password.');
    } else if (query.get('expired')) {
      this.info.set('Your session expired. Please log in again.');
    }
  }

  fieldError(name: 'email' | 'password'): string | null {
    const control = this.form.controls[name];
    if (!control.invalid || !(control.touched || control.dirty)) {
      return null;
    }
    return name === 'email' ? 'Enter a valid email address' : 'Enter your password';
  }

  submit(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      return;
    }

    this.loading.set(true);
    this.error.set(null);

    const { email, password } = this.form.getRawValue();
    this.auth.login({ email: email.trim(), password }).subscribe({
      next: (res) => {
        const returnUrl = this.safeReturnUrl(this.route.snapshot.queryParamMap.get('returnUrl'));
        this.router.navigateByUrl(returnUrl ?? homeFor(res.user.role));
      },
      error: (err) => {
        this.error.set(errorMessage(err, 'Could not log in. Please try again.'));
        this.loading.set(false);
      },
    });
  }

  // Only allow redirects to pages inside this app
  private safeReturnUrl(url: string | null): string | null {
    if (!url || !url.startsWith('/') || url.startsWith('//') || url.startsWith('/auth')) {
      return null;
    }
    return url;
  }
}