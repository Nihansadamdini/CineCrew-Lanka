import { HttpErrorResponse } from '@angular/common/http';

// Turns a backend error into one readable sentence.
export function errorMessage(
  err: unknown,
  fallback = 'Something went wrong. Please try again.',
): string {
  if (err instanceof HttpErrorResponse) {
    if (err.status === 0) {
      return 'Cannot reach the server. Please check that the backend is running.';
    }
    const detail = err.error?.detail;
    if (typeof detail === 'string') {
      return detail;
    }
    if (Array.isArray(detail) && detail.length > 0) {
      const messages = detail
        .map((d: { msg?: string }) => String(d.msg ?? '').replace(/^Value error, /, ''))
        .filter((m: string) => m.length > 0);
      if (messages.length > 0) {
        return messages.join('. ');
      }
    }
  }
  return fallback;
}