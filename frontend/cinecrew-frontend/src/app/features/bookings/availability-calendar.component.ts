import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Availability, BookingService, PLAIN_STYLES, errorText } from './booking.service';

interface Cell {
  date: string;
  day: number;
  state: string;
}

@Component({
  selector: 'app-availability-calendar',
  imports: [FormsModule],
  styles: [
    PLAIN_STYLES,
    `
    .grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px; max-width: 520px; }
    .head { font-weight: bold; text-align: center; padding: 4px 0; }
    .cell { border: 1px solid #999; min-height: 44px; padding: 4px; font-size: 13px; }
    .booked { background: #000; color: #fff; }
    .blocked { background: #bbb; }
    .available { border: 3px double #000; }
    .empty { border: none; }
    .legend span { display: inline-block; margin-right: 12px; }
    `,
  ],
  template: `
    <h2>Availability calendar</h2>
    <p class="note">Temporary: type a user id until login is ready.</p>
    <label>User id
      <input type="number" [(ngModel)]="userId" />
    </label>
    <button (click)="load()">Load</button>

    @if (error()) {
      <div class="error">{{ error() }}</div>
    }

    <div>
      <button (click)="prev()">Previous</button>
      <strong>{{ monthLabel() }}</strong>
      <button (click)="next()">Next</button>
    </div>

    <p class="legend note">
      <span><b>Black</b> = booked (accepted or confirmed)</span>
      <span><b>Grey</b> = blocked</span>
      <span><b>Double border</b> = available</span>
    </p>

    <div class="grid">
      @for (d of weekdays; track d) {
        <div class="head">{{ d }}</div>
      }
      @for (c of cells(); track $index) {
        <div class="cell" [class]="'cell ' + c.state">{{ c.day || '' }}</div>
      }
    </div>

    <h3>Add a date range</h3>
    <label>From
      <input type="date" [(ngModel)]="newSlot.start_date" />
    </label>
    <label>To
      <input type="date" [(ngModel)]="newSlot.end_date" />
    </label>
    <label>Type
      <select [(ngModel)]="newSlot.slot_type">
        <option value="available">Available</option>
        <option value="blocked">Blocked</option>
      </select>
    </label>
    <label>Note
      <input type="text" [(ngModel)]="newSlot.note" />
    </label>
    <button (click)="addSlot()">Add</button>

    <h3>My saved ranges</h3>
    @if (!data() || data()!.slots.length === 0) {
      <p>No saved ranges.</p>
    } @else {
      <table>
        <tr><th>From</th><th>To</th><th>Type</th><th>Note</th><th></th></tr>
        @for (s of data()!.slots; track s.id) {
          <tr>
            <td>{{ s.start_date }}</td>
            <td>{{ s.end_date }}</td>
            <td>{{ s.slot_type }}</td>
            <td>{{ s.note }}</td>
            <td><button (click)="removeSlot(s.id)">Delete</button></td>
          </tr>
        }
      </table>
    }
  `,
})
export class AvailabilityCalendarComponent {
  private api = inject(BookingService);

  weekdays = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  userId = 12;
  newSlot = { start_date: '', end_date: '', slot_type: 'available', note: '' };

  year = signal(new Date().getFullYear());
  month = signal(new Date().getMonth()); // 0 = January
  data = signal<Availability | null>(null);
  error = signal('');

  monthLabel = computed(() =>
    new Date(this.year(), this.month(), 1).toLocaleString('en', {
      month: 'long',
      year: 'numeric',
    })
  );

  cells = computed<Cell[]>(() => {
    const y = this.year();
    const m = this.month();
    const firstWeekday = new Date(y, m, 1).getDay();
    const daysInMonth = new Date(y, m + 1, 0).getDate();
    const out: Cell[] = [];
    for (let i = 0; i < firstWeekday; i++) out.push({ date: '', day: 0, state: 'empty' });
    for (let d = 1; d <= daysInMonth; d++) {
      const date = `${y}-${String(m + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
      out.push({ date, day: d, state: this.stateOf(date) });
    }
    return out;
  });

  // Dates are "YYYY-MM-DD" text, so they can be compared directly
  private stateOf(date: string): string {
    const data = this.data();
    if (!data) return 'none';
    if (data.booked.some((b) => date >= b.start_date && date <= b.end_date)) return 'booked';
    if (data.slots.some((s) => s.slot_type === 'blocked' && date >= s.start_date && date <= s.end_date))
      return 'blocked';
    if (data.slots.some((s) => s.slot_type === 'available' && date >= s.start_date && date <= s.end_date))
      return 'available';
    return 'none';
  }

  prev() {
    if (this.month() === 0) {
      this.month.set(11);
      this.year.update((y) => y - 1);
    } else {
      this.month.update((m) => m - 1);
    }
  }

  next() {
    if (this.month() === 11) {
      this.month.set(0);
      this.year.update((y) => y + 1);
    } else {
      this.month.update((m) => m + 1);
    }
  }

  load() {
    this.error.set('');
    this.api.availability(this.userId).subscribe({
      next: (d) => this.data.set(d),
      error: (e) => this.error.set(errorText(e)),
    });
  }

  addSlot() {
    this.error.set('');
    if (!this.newSlot.start_date || !this.newSlot.end_date) {
      this.error.set('Please choose both dates.');
      return;
    }
    if (this.newSlot.start_date > this.newSlot.end_date) {
      this.error.set('The start date cannot be after the end date.');
      return;
    }
    this.api.addSlot({ user_id: this.userId, ...this.newSlot }).subscribe({
      next: () => this.load(),
      error: (e) => this.error.set(errorText(e)),
    });
  }

  removeSlot(id: number) {
    this.error.set('');
    this.api.deleteSlot(id).subscribe({
      next: () => this.load(),
      error: (e) => this.error.set(errorText(e)),
    });
  }
}