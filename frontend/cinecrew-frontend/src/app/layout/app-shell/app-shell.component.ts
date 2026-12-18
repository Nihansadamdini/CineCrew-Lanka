import { Component, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { AuthStateService } from '../../core/services/auth-state.service';

@Component({
    selector: 'app-shell',
    standalone: true,
    imports: [CommonModule, RouterModule],
    template: `
        <div class="min-h-screen flex flex-col bg-slate-50 text-slate-900">
          <!--Top Navigation Bar -->
            <header class="sticky top-0 z-40 bg-slate-900 text-white shadow-md" >
              <div class="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between" >
               <!--Brand + Mobile Menu Button-->
               <div class="flex items-center gap-3" >
                <button
                  type="button"
                  class= "md:hidden p-2 rounded hover:bg-slate-800"
                  (click) = "mobileMenuOpen.set(!mobileMenuOpen())"
                  aria - label="Toggle Menu"
                >
                  ≡
                </button>
                <a routerLink = "/" class= "text-xl font-bold tracking-tight text-amber-400" >
                  CineCrew Lanka
                </a>
               </div>

<!--Desktop Navigation Links-->
<nav class="hidden md:flex items-center gap-6 text-sm font-medium" >
<a routerLink="/talents" routerLinkActive = "text-amber-400" > Talents </a>
< a routerLink = "/explore" routerLinkActive = "text-amber-400" > Vendors & Locations </a>

                @if (authState.hasRole(['talent'])) {
    <a routerLink="/talents/dashboard" routerLinkActive = "text-amber-400" > My Dashboard </a>
}
@if (authState.hasRole(['director'])) {
    <a routerLink="/projects" routerLinkActive = "text-amber-400" > Projects </a>
        < a routerLink = "/ai-casting" routerLinkActive = "text-amber-400" > AI Casting </a>
}
@if (authState.isAuthenticated()) {
    <a routerLink="/bookings" routerLinkActive = "text-amber-400" > Bookings </a>
}
</nav>

    <!--Right Auth Actions-->
        <div class="flex items-center gap-3 text-sm" >
            @if (authState.isAuthenticated()) {
                <span class="hidden sm:inline text-slate-300" >
                    {{ authState.currentUser()?.full_name }
            }
</span>
    < button
        (click)="logout()"
class="px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-amber-400"
    >
    Logout
    </button>
                }   @else {
    <a routerLink="/auth/login" class="hover:text-amber-400" > Login </a>
        < a
    routerLink = "/auth/register"
    class="px-3 py-1.5 rounded bg-amber-500 text-slate-950 font-semibold hover:bg-amber-400"
        >
        Join
        </a>
}
</div>
    </div>

    <!--Mobile Slide - Down Drawer-->
        @if (mobileMenuOpen()) {
            <nav class="md:hidden bg-slate-800 px-4 py-3 flex flex-col gap-3 text-sm border-t border-slate-700">
              <a routerLink="/talents" (click)="mobileMenuOpen.set(false)">Talents</a>
              <a routerLink="/explore" (click)="mobileMenuOpen.set(false)">Vendors & Location</a>
              @if (authState.hasRole(['talent'])) {
                <a routerLink="/talents/dashboard" (click="mobileMenuOpen.set(false)">My Dashboard</a>)
              }
              @if (uthState.hasRole(['director'])) {
                <a routerLink="/projects" (click)="mobileMenuOpen.set(false)">Projects</a>
                <a routerLink="/ai-casting" (click)="mobileMenuOpen.set(false)">AI Casting</a>
              }
              @if (authState.isAuthenticated()) {
                <a routerLink="/bookings" (click)="mobileMenuOpen.set(false)">Bookings</a>
              }
            </nav>
        }
    </header>

    <!-- Main Page Content (Teammate Modules Render Here) -->
    <main class="flex-1 max-w-7xl w-full mx-auto px-4 py-6">
        <router-outlet />
    </main>

    <!-- Footer -->
    <footer class="bg-slate-900 text-slate-400 text-xs py-4 text-center">
        © 2026 CineCrew Lanka • Sri Lankan Film & Teledrama Production Platform
    </footer>
</div>
    `,
})
export class AppShellComponent {
    authState = inject(AuthStateService);
    private router = inject(Router);
    mobileMenuOpen = signal(false);

    logout(): void {
        this.authState.clearSession();
        this.router.navigate(['/auth/login']);
    }
}