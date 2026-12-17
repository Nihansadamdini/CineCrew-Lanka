import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { ProductionService } from '../../production.service';
import { Dashboard, DemoUser, Production } from '../../production.models';

@Component({
    selector: 'app-productions-page',
    imports: [FormsModule, RouterLink],
    templateUrl: './productions-page.html',
    styleUrl: './productions-page.css',
})
export class ProductionsPage {
    api = inject(ProductionService);
    productions = signal<Production[]>([]);
    dash = signal<Dashboard | null>(null);
    users = signal<DemoUser[]>([]);
    error = signal('');
    form = { title: '', type: 'film', start_date: '', end_date: '' };

    isDirector = computed(() => this.users().find(u => u.id === this.api.userId())?.role === 'director');

    constructor() {
        this.api.demoUsers().subscribe(u => this.users.set(u));
        this.load();
    }

    load() {
        this.api.list().subscribe(p => this.productions.set(p));
        this.api.dashboard().subscribe(d => this.dash.set(d));
    }

    switchUser(id: number) {
        this.api.userId.set(Number(id));
        this.load();
    }

    create() {
        if (!this.form.title.trim()) { this.error.set('Title is required'); return; }
        this.error.set('');
        this.api.create({
            title: this.form.title,
            type: this.form.type,
            start_date: this.form.start_date || null,
            end_date: this.form.end_date || null,
        }).subscribe({
            next: () => { this.form = { title: '', type: 'film', start_date: '', end_date: '' }; this.load(); },
            error: e => this.error.set(e.error?.detail ?? 'Could not create production'),
        });
    }

    remove(id: number) {
        if (confirm('Delete this production and all its tasks?')) {
            this.api.remove(id).subscribe(() => this.load());
        }
    }
}
