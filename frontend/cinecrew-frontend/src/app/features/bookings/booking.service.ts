import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';

// Change this if the team keeps the API address in a shared config file
export const BOOKING_API = 'http://127.0.0.1:8000';

export interface Booking {
  id: number;
  production_id: number;
  director_id: number;
  target_user_id: number;
  target_type: string;
  start_date: string;
  end_date: string;
  details?: string | null;
  status: string;
}

export interface BookingCreated extends Booking {
  clash_warning: boolean;
  clashing_booking_ids: number[];
}

export interface Slot {
  id: number;
  user_id: number;
  start_date: string;
  end_date: string;
  slot_type: string;
  note?: string | null;
}

export interface BookedRange {
  id: number;
  start_date: string;
  end_date: string;
  status: string;
}

export interface Availability {
  user_id: number;
  slots: Slot[];
  booked: BookedRange[];
}

export interface AvailabilityCheck {
  user_id: number;
  start_date: string;
  end_date: string;
  has_clash: boolean;
  clashing_bookings: BookedRange[];
}

export type BookingAction = 'accept' | 'decline' | 'confirm' | 'cancel';

export function errorText(err: any): string {
  const d = err?.error?.detail;
  if (typeof d === 'string') return d;
  if (Array.isArray(d)) return d.map((x: any) => x.msg).join('; ');
  return err?.message || 'Something went wrong';
}

export const PLAIN_STYLES = `
  :host { display: block; padding: 16px; font-family: Arial, sans-serif; color: #000; }
  label { display: block; margin: 8px 0; }
  input, select, textarea { margin-left: 8px; padding: 4px; }
  button { margin: 4px 4px 4px 0; padding: 6px 12px; border: 1px solid #000; background: #fff; cursor: pointer; }
  button:hover { background: #eee; }
  table { border-collapse: collapse; width: 100%; margin-top: 12px; }
  th, td { border: 1px solid #000; padding: 6px; text-align: left; }
  .error { border: 2px solid #000; padding: 8px; margin: 8px 0; font-weight: bold; }
  .ok { border: 1px solid #000; padding: 8px; margin: 8px 0; }
  .note { font-size: 12px; }
  input, select, textarea { max-width: 100%; box-sizing: border-box; }
  @media (max-width: 640px) {
    :host { padding: 8px; }
    table.stack, table.stack tbody, table.stack tr, table.stack td { display: block; width: 100%; box-sizing: border-box; }
    table.stack tr.head-row { display: none; }
    table.stack tr { border: 2px solid #000; margin-bottom: 12px; }
    table.stack td { border: none; border-bottom: 1px solid #000; padding: 6px 8px; }
    table.stack td::before { content: attr(data-label) ": "; font-weight: bold; }
  }
`;

@Injectable({ providedIn: 'root' })
export class BookingService {
  private http = inject(HttpClient);

  create(body: {
    production_id: number;
    director_id: number;
    target_user_id: number;
    target_type: string;
    start_date: string;
    end_date: string;
    details?: string;
  }) {
    return this.http.post<BookingCreated>(`${BOOKING_API}/bookings`, body);
  }

  directorList(directorId: number) {
    return this.http.get<Booking[]>(`${BOOKING_API}/bookings/director/${directorId}`);
  }

  inbox(userId: number) {
    return this.http.get<Booking[]>(`${BOOKING_API}/bookings/inbox/${userId}`);
  }

  action(bookingId: number, action: BookingAction, userId: number) {
    return this.http.post<Booking>(`${BOOKING_API}/bookings/${bookingId}/${action}`, {
      user_id: userId,
    });
  }

  availability(userId: number) {
    return this.http.get<Availability>(`${BOOKING_API}/availability/${userId}`);
  }

  check(userId: number, startDate: string, endDate: string) {
    return this.http.get<AvailabilityCheck>(`${BOOKING_API}/availability/${userId}/check`, {
      params: { start_date: startDate, end_date: endDate },
    });
  }

  addSlot(body: {
    user_id: number;
    start_date: string;
    end_date: string;
    slot_type: string;
    note?: string;
  }) {
    return this.http.post<Slot>(`${BOOKING_API}/availability/slots`, body);
  }

  deleteSlot(slotId: number) {
    return this.http.delete<void>(`${BOOKING_API}/availability/slots/${slotId}`);
  }
}