import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute } from '@angular/router';
import { BookingCreated, BookingService, PLAIN_STYLES, errorText } from './booking.service';

@Component({
  selector: 'app-booking-form',
  imports: [FormsModule],
  styles: [PLAIN_STYLES],
  template: `
    <h2>New booking request</h2>
    <p class="note">Temporary: type the ids by hand until login is ready.</p>

    <label>Your director id
      <input type="number" [(ngModel)]="form.director_id" />
    </label>
    <label>Production id
      <input type="number" [(ngModel)]="form.production_id" />
    </label>
    <label>Person to book (user id)
      <input type="number" [(ngModel)]="form.target_user_id" />
    </label>
    <label>Type
      <select [(ngModel)]="form.target_type">
        <option value="talent">Talent</option>
        <option value="vendor">Vendor</option>
        <option value="location">Location</option>
      </select>
    </label>
    <label>Start date
      <input type="date" [(ngModel)]="form.start_date" />
    </label>
    <label>End date
      <input type="date" [(ngModel)]="form.end_date" />
    </label>
    <label>Details
      <textarea rows="3" [(ngModel)]="form.details"></textarea>
    </label>

    <button (click)="checkAvailability()">Check availability</button>
    <button (click)="submit()">Send request</button>

    @if (warning()) {
      <div class="error">{{ warning() }}</div>
    }
    @if (error()) {
      <div class="error">{{ error() }}</div>
    }
    @if (created(); as c) {
      <div class="ok">
        Request #{{ c.id }} sent. Status: {{ c.status }}.
        @if (c.clash_warning) {
          Warning: these dates overlap an existing booking for this person.
        }
      </div>
    }
  `,
})
export class BookingFormComponent {
  private api = inject(BookingService);
  private route = inject(ActivatedRoute);

  form = {
    director_id: 1,
    production_id: 1,
    target_user_id: 12,
    target_type: 'talent',
    start_date: '',
    end_date: '',
    details: '',
  };

  warning = signal('');
  error = signal('');
  created = signal<BookingCreated | null>(null);

  constructor() {
    // Lets a profile page or shortlist open this form with the person filled in
    const q = this.route.snapshot.queryParamMap;
    if (q.get('target_user_id')) this.form.target_user_id = Number(q.get('target_user_id'));
    if (q.get('target_type')) this.form.target_type = q.get('target_type')!;
    if (q.get('production_id')) this.form.production_id = Number(q.get('production_id'));
  }

  private datesOk(): boolean {
    if (!this.form.start_date || !this.form.end_date) {
      this.error.set('Please choose both a start date and an end date.');
      return false;
    }
    if (this.form.start_date > this.form.end_date) {
      this.error.set('The start date cannot be after the end date.');
      return false;
    }
    return true;
  }

  checkAvailability() {
    this.error.set('');
    this.warning.set('');
    if (!this.datesOk()) return;
    this.api
      .check(this.form.target_user_id, this.form.start_date, this.form.end_date)
      .subscribe({
        next: (r) =>
          this.warning.set(
            r.has_clash
              ? 'Not available: this person already has an accepted or confirmed booking on these dates.'
              : ''
          ),
        error: (e) => this.error.set(errorText(e)),
      });
  }

  submit() {
    this.error.set('');
    this.warning.set('');
    this.created.set(null);
    if (!this.datesOk()) return;
    this.api.create(this.form).subscribe({
      next: (b) => this.created.set(b),
      error: (e) => this.error.set(errorText(e)),
    });
  }
}