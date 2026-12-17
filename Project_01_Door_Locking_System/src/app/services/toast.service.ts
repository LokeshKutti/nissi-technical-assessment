import { Injectable, signal } from '@angular/core';

export interface Toast {
  text: string;
  type: 'success' | 'error';
}

// Shows a short success or error message that disappears by itself.
@Injectable({ providedIn: 'root' })
export class ToastService {
  readonly toast = signal<Toast | null>(null);
  private timer?: ReturnType<typeof setTimeout>;

  success(text: string): void {
    this.show({ text, type: 'success' });
  }

  error(text: string): void {
    this.show({ text, type: 'error' });
  }

  private show(toast: Toast): void {
    clearTimeout(this.timer);
    this.toast.set(toast);
    this.timer = setTimeout(() => this.toast.set(null), 3000);
  }
}
