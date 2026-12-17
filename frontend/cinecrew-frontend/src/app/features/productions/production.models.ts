export type Status = 'todo' | 'in_progress' | 'in_review' | 'done';
export type Priority = 'low' | 'medium' | 'high';

export interface Production {
    id: number;
    title: string;
    type: string;
    start_date: string | null;
    end_date: string | null;
    director_id: number;
}

export interface Task {
    id: number;
    production_id: number;
    title: string;
    description: string | null;
    assignee_id: number | null;
    due_date: string | null;
    priority: Priority;
    status: Status;
}

export interface TaskComment {
    id: number;
    task_id: number;
    author_id: number;
    content: string;
    created_at: string;
}

export interface Member { id: number; production_id: number; user_id: number; role_label: string; }
export interface DemoUser { id: number; name: string; role: string; }

export interface Dashboard {
    role: string;
    productions: number;
    tasks_total: number;
    overdue: number;
    by_status: Record<Status, number>;
}
