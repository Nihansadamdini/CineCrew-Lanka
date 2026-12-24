import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import {
  Booking,
  BookingAction,
  BookingService,
  PLAIN_STYLES,
  errorText,
} from './booking.service';

@Component({
  selector: 'app-director-bookings',
  imports: [FormsModule],
  styles: [PLAIN_STYLES],
  template: `
    <h2>My booking requests</h2>
    <p class="note">Temporary: type your director id until login is ready.</p>
    <label>Director id
      <input type="number" [(ngModel)]="directorId" />
    </label>
    <button (click)="load()">Load</button>

    @if (error()) {
      <div class="error">{{ error() }}</div>
    }

    @if (items().length === 0) {
      <p>No bookings to show.</p>
    } @else {
        <table class="stack">
          <tr class="head-row">
            <th>#</th><th>Person</th><th>Type</th><th>Start</th><th>End</th>
            <th>Status</th><th>Actions</th>
          </tr>
          @for (b of items(); track b.id) {
            <tr>
              <td data-label="Booking #">{{ b.id }}</td>
              <td data-label="Person">{{ b.target_user_id }}</td>
              <td data-label="Type">{{ b.target_type }}</td>
              <td data-label="Start">{{ b.start_date }}</td>
              <td data-label="End">{{ b.end_date }}</td>
              <td data-label="Status">{{ b.status }}</td>
              <td data-label="Actions">
                @if (b.status === 'Accepted') {
                  <button (click)="act(b, 'confirm')">Confirm</button>
                }
                @if (b.status === 'Requested' || b.status === 'Accepted' || b.status === 'Confirmed') {
                  <button (click)="act(b, 'cancel')">Cancel</button>
                }
              </td>
            </tr>
          }
        </table>
    }
  `,
})
export class DirectorBookingsComponent {
  private api = inject(BookingService);

  directorId = 1;
  items = signal<Booking[]>([]);
  error = signal('');

  load() {
    this.error.set('');
    this.api.directorList(this.directorId).subscribe({
      next: (list) => this.items.set(list),
      error: (e) => this.error.set(errorText(e)),
    });
  }

  act(b: Booking, action: BookingAction) {
    this.error.set('');
    this.api.action(b.id, action, this.directorId).subscribe({
      next: () => this.load(),
      error: (e) => this.error.set(errorText(e)),
    });
  }
}