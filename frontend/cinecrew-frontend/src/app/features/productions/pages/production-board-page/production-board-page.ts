import { Component, computed, inject, signal } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import {
    CdkDrag, CdkDragDrop, CdkDropList, CdkDropListGroup, transferArrayItem,
} from '@angular/cdk/drag-drop';
import { ProductionService } from '../../production.service';
import { DemoUser, Member, Priority, Production, Status, Task, TaskComment } from '../../production.models';

@Component({
    selector: 'app-production-board-page',
    imports: [FormsModule, RouterLink, CdkDropListGroup, CdkDropList, CdkDrag],
    templateUrl: './production-board-page.html',
    styleUrl: './production-board-page.css',
})
export class ProductionBoardPage {
    private api = inject(ProductionService);
    readonly id = Number(inject(ActivatedRoute).snapshot.paramMap.get('id'));

    columns: { key: Status; label: string }[] = [
        { key: 'todo', label: 'To Do' },
        { key: 'in_progress', label: 'In Progress' },
        { key: 'in_review', label: 'In Review' },
        { key: 'done', label: 'Done' },
    ];

    production = signal<Production | null>(null);
    users = signal<DemoUser[]>([]);
    members = signal<Member[]>([]);
    cols = signal<Record<Status, Task[]>>({ todo: [], in_progress: [], in_review: [], done: [] });
    selected = signal<Task | null>(null);
    comments = signal<TaskComment[]>([]);
    error = signal('');

    newComment = '';
    form = { title: '', assignee_id: null as number | null, due_date: '', priority: 'medium' };
    memberToAdd: number | null = null;

    isDirector = computed(() => this.users().find(u => u.id === this.api.userId())?.role === 'director');
    teamUsers = computed(() => this.users().filter(u => u.role === 'team_member'));

    constructor() {
        this.api.demoUsers().subscribe(u => this.users.set(u));
        this.reload();
    }

    name(userId: number | null): string {
        if (userId === null) return 'Unassigned';
        return this.users().find(u => u.id === userId)?.name ?? `User ${userId}`;
    }

    reload() {
        this.api.get(this.id).subscribe({
            next: p => this.production.set(p),
            error: e => this.error.set(e.error?.detail ?? 'Cannot open this production'),
        });
        this.api.tasks(this.id).subscribe(tasks => {
            const c: Record<Status, Task[]> = { todo: [], in_progress: [], in_review: [], done: [] };
            tasks.forEach(t => c[t.status].push(t));
            this.cols.set(c);
        });
        this.api.members(this.id).subscribe(m => this.members.set(m));
    }

    drop(e: CdkDragDrop<Task[]>, target: Status) {
        if (e.previousContainer === e.container) return;
        const task: Task = e.item.data;
        transferArrayItem(e.previousContainer.data, e.container.data, e.previousIndex, e.currentIndex);
        task.status = target;
        this.cols.update(c => ({ ...c }));
        this.api.updateTask(task.id, { status: target }).subscribe({
            error: () => { this.error.set('You are not allowed to move that task'); this.reload(); },
        });
    }

    createTask() {
        if (!this.form.title.trim()) return;
        this.api.addTask(this.id, {
            title: this.form.title,
            assignee_id: this.form.assignee_id,
            due_date: this.form.due_date || null,
            priority: this.form.priority as Priority,
        }).subscribe({
            next: () => { this.form = { title: '', assignee_id: null, due_date: '', priority: 'medium' }; this.reload(); },
            error: e => this.error.set(e.error?.detail ?? 'Could not create task'),
        });
    }

    addMember() {
        if (this.memberToAdd === null) return;
        this.api.addMember(this.id, this.memberToAdd).subscribe({
            next: () => { this.memberToAdd = null; this.reload(); },
            error: e => this.error.set(e.error?.detail ?? 'Could not add member'),
        });
    }

    removeMember(userId: number) {
        this.api.removeMember(this.id, userId).subscribe(() => this.reload());
    }

    open(t: Task) {
        this.selected.set(t);
        this.api.comments(t.id).subscribe({ next: c => this.comments.set(c), error: () => this.comments.set([]) });
    }

    close() { this.selected.set(null); }

    sendComment() {
        const t = this.selected();
        if (!t || !this.newComment.trim()) return;
        this.api.addComment(t.id, this.newComment).subscribe(c => {
            this.comments.update(list => [...list, c]);
            this.newComment = '';
        });
    }

    deleteTask() {
        const t = this.selected();
        if (!t || !confirm('Delete this task?')) return;
        this.api.deleteTask(t.id).subscribe(() => { this.close(); this.reload(); });
    }
}
