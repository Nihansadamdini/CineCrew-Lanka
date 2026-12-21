import { Routes } from '@angular/router';
import { DashboardLayout } from './core/layout/dashboard-layout/dashboard-layout';
import { AiCastingPage } from './features/ai-casting/pages/ai-casting-page/ai-casting-page';
import { TalentPage } from './features/talent/pages/talent-page/talent-page';
import { authGuard } from './core/guards/auth.guard';
import { roleGuard } from './core/guards/role.guard';
import { ProductionsPage } from './features/productions/pages/productions-page/productions-page';
import { ProductionBoardPage } from './features/productions/pages/production-board-page/production-board-page';
import { BookingFormComponent } from './features/bookings/booking-form.component';
import { DirectorBookingsComponent } from './features/bookings/director-bookings.component';
import { BookingInboxComponent } from './features/bookings/booking-inbox.component';
import { AvailabilityCalendarComponent } from './features/bookings/availability-calendar.component';

export const routes: Routes = [
  // Login, register, forgot/reset password (no sidebar, no login needed)
  {
    path: 'auth',
    loadChildren: () => import('./core/auth/auth.routes').then((m) => m.AUTH_ROUTES),
  },

  // Everything inside the dashboard layout needs a logged-in user
  {
    path: '',
    component: DashboardLayout,
    canActivate: [authGuard],
    children: [
      {
        path: 'ai-casting',
        component: AiCastingPage,
        canActivate: [roleGuard(['director_producer', 'admin'])],
        data: {
          title: 'Cast AI',
          subtitle: 'LLM-powered casting intelligence',
        },
      },
      {
        path: 'talent',
        component: TalentPage,
        data: {
          title: 'Talent Directory',
          subtitle: 'Discover and connect with talented individuals',
        },
      },
      {
        path: '',
        redirectTo: 'ai-casting',
        pathMatch: 'full',
      },

      {
        path: 'productions',
        component: ProductionsPage,
        data: { title: 'My Productions', subtitle: 'Create and manage your productions' },
      },
      {
        path: 'productions/:id',
        component: ProductionBoardPage,
        data: { title: 'Production Board', subtitle: 'Drag tasks across the board' },
      },
      { path: 'production-board', redirectTo: 'productions', pathMatch: 'full' },

      {
        path: 'bookings/new',
        component: BookingFormComponent,
        data: { title: 'New Booking', subtitle: 'Send a booking request' },
      },
      {
        path: 'bookings/director',
        component: DirectorBookingsComponent,
        data: { title: 'My Booking Requests', subtitle: 'Confirm or cancel your requests' },
      },
      {
        path: 'bookings/inbox',
        component: BookingInboxComponent,
        data: { title: 'Booking Inbox', subtitle: 'Accept or decline requests sent to you' },
      },
      {
        path: 'bookings/availability',
        component: AvailabilityCalendarComponent,
        data: { title: 'Availability', subtitle: 'Booked, blocked and free dates' },
      },
    ],
  },

  { path: '**', redirectTo: '' },
];