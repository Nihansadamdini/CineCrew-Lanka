import { Component, inject, DestroyRef, Output, EventEmitter, computed } from '@angular/core';
import { Router, NavigationEnd } from '@angular/router';
import { filter } from 'rxjs';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import {
  LucideClapperboard,
  LucideSunMoon,
  LucideBell,
  LucideMenu,
  LucideLogOut,
} from '@lucide/angular';
import { AuthStateService } from '../../services/auth-state.service';
import { AuthService } from '../../auth/auth.service';

@Component({
  imports: [LucideClapperboard, LucideSunMoon, LucideBell, LucideMenu, LucideLogOut],
  selector: 'app-header',
  styleUrl: './header.css',
  templateUrl: './header.html',
})
export class Header {
  @Output() menuToggle = new EventEmitter<void>();
  pageTitle = 'Cast AI';
  pageSubtitle = 'LLM-powered casting intelligence';

  private router = inject(Router);
  private destroyRef = inject(DestroyRef);
  private authState = inject(AuthStateService);
  private auth = inject(AuthService);

  userName = computed(() => this.authState.currentUser()?.full_name ?? '');
  userInitial = computed(() => (this.userName().trim().charAt(0) || '?').toUpperCase());

  constructor() {
    this.updatePageInfo();

    this.router.events
      .pipe(
        filter((event) => event instanceof NavigationEnd),
        takeUntilDestroyed(this.destroyRef),
      )
      .subscribe(() => {
        this.updatePageInfo();
      });
  }

  updatePageInfo() {
    let activeRoute = this.router.routerState.snapshot.root;

    while (activeRoute.firstChild) {
      activeRoute = activeRoute.firstChild;
    }

    this.pageTitle = activeRoute.data['title'] ?? 'CineCrew Lanka';
    this.pageSubtitle = activeRoute.data['subtitle'] ?? '';
  }

  logout() {
    this.auth.logout();
  }
}