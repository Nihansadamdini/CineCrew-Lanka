import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable, inject, signal } from '@angular/core';
import { Dashboard, DemoUser, Member, Production, Task, TaskComment } from './production.models';

const API = 'http://localhost:8000/api';

@Injectable({ providedIn: 'root' })
export class ProductionService {
    private http = inject(HttpClient);

    // TEMPORARY: which demo user is "logged in". Replace with real login later.
    userId = signal(1);

    private opts() {
        return { headers: new HttpHeaders({ 'X-Demo-User': String(this.userId()) }) };
    }

    demoUsers() { return this.http.get<DemoUser[]>(`${API}/demo-users`); }
    dashboard() { return this.http.get<Dashboard>(`${API}/dashboard`, this.opts()); }

    list() { return this.http.get<Production[]>(`${API}/productions`, this.opts()); }
    get(id: number) { return this.http.get<Production>(`${API}/productions/${id}`, this.opts()); }
    create(body: Partial<Production>) { return this.http.post<Production>(`${API}/productions`, body, this.opts()); }
    remove(id: number) { return this.http.delete(`${API}/productions/${id}`, this.opts()); }

    members(pid: number) { return this.http.get<Member[]>(`${API}/productions/${pid}/members`, this.opts()); }
    addMember(pid: number, user_id: number) {
        return this.http.post<Member>(`${API}/productions/${pid}/members`, { user_id }, this.opts());
    }
    removeMember(pid: number, user_id: number) {
        return this.http.delete(`${API}/productions/${pid}/members/${user_id}`, this.opts());
    }

    tasks(pid: number) { return this.http.get<Task[]>(`${API}/productions/${pid}/tasks`, this.opts()); }
    addTask(pid: number, body: Partial<Task>) {
        return this.http.post<Task>(`${API}/productions/${pid}/tasks`, body, this.opts());
    }
    updateTask(id: number, body: Partial<Task>) { return this.http.patch<Task>(`${API}/tasks/${id}`, body, this.opts()); }
    deleteTask(id: number) { return this.http.delete(`${API}/tasks/${id}`, this.opts()); }

    comments(tid: number) { return this.http.get<TaskComment[]>(`${API}/tasks/${tid}/comments`, this.opts()); }
    addComment(tid: number, content: string) {
        return this.http.post<TaskComment>(`${API}/tasks/${tid}/comments`, { content }, this.opts());
    }
}
