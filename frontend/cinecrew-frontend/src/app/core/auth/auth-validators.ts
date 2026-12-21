import { AbstractControl, ValidationErrors } from '@angular/forms';

// Same rule as the backend: at least one letter and one number
export function strongPassword(control: AbstractControl): ValidationErrors | null {
  const value = String(control.value ?? '');
  if (!value) {
    return null;
  }
  return /[A-Za-z]/.test(value) && /\d/.test(value) ? null : { weak: true };
}

// Put on a form group that has "password" and "confirm" controls
export function passwordsMatch(group: AbstractControl): ValidationErrors | null {
  const password = group.get('password')?.value;
  const confirm = group.get('confirm')?.value;
  return password === confirm ? null : { mismatch: true };
}