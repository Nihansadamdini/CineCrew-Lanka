import { Component, Input, OnInit, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import {
  Booking,
  BookingAction,
  BookingService,
  PLAIN_STYLES,
  errorText,
} from './booking.service';

@Component({
  selector: 'app-booking-inbox',
  imports: [FormsModule],
  styles: [PLAIN_STYLES],
  template: `
    <h2>Booking requests for me</h2>
    <p class="note">Temporary: type your user id until login is ready.</p>
    <label>My user id
      <input type="number" [(ngModel)]="userId" />
    </label>
    <button (click)="load()">Load</button>

    @if (error()) {
      <div class="error">{{ error() }}</div>
    }

    @if (items().length === 0) {
      <p>No booking requests.</p>
    } @else {
      <table class="stack">
        <tr class="head-row">
          <th>#</th><th>From director</th><th>Production</th><th>Start</th><th>End</th>
          <th>Details</th><th>Status</th><th>Actions</th>
        </tr>
        @for (b of items(); track b.id) {
          <tr>
            <td data-label="Booking #">{{ b.id }}</td>
            <td data-label="From director">{{ b.director_id }}</td>
            <td data-label="Production">{{ b.production_id }}</td>
            <td data-label="Start">{{ b.start_date }}</td>
            <td data-label="End">{{ b.end_date }}</td>
            <td data-label="Details">{{ b.details }}</td>
            <td data-label="Status">{{ b.status }}</td>
            <td data-label="Actions">
              @if (b.status === 'Requested') {
                <button (click)="act(b, 'accept')">Accept</button>
                <button (click)="act(b, 'decline')">Decline</button>
              }
              @if (b.status === 'Accepted' || b.status === 'Confirmed') {
                <button (click)="act(b, 'cancel')">Cancel</button>
              }
            </td>
          </tr>
        }
      </table>
    }
  `,
})
export class BookingInboxComponent implements OnInit {
  private api = inject(BookingService);

  @Input() userId = 12;
  items = signal<Booking[]>([]);
  error = signal('');

  ngOnInit() {
    this.load();
  }

  load() {
    this.error.set('');
    this.api.inbox(this.userId).subscribe({
      next: (list) => this.items.set(list),
      error: (e) => this.error.set(errorText(e)),
    });
  }

  act(b: Booking, action: BookingAction) {
    this.error.set('');
    this.api.action(b.id, action, this.userId).subscribe({
      next: () => this.load(),
      error: (e) => this.error.set(errorText(e)),
    });
  }
}