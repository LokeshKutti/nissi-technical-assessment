import { Injectable, computed, signal } from '@angular/core';
import { MOCK_EMPLOYEES } from '../data/mock-employees';
import { Employee } from '../models/employee';

const STORAGE_KEY = 'door-access-employees';

// The single place that holds employee data. Every page reads from here,
// so a change made on one page is seen on all pages.
@Injectable({ providedIn: 'root' })
export class EmployeeService {
  private readonly list = signal<Employee[]>(this.load());

  readonly employees = this.list.asReadonly();

  // computed() values update automatically when the list changes.
  readonly total = computed(() => this.list().length);
  readonly allowed = computed(() => this.list().filter((e) => e.accessStatus === 'Allowed').length);
  readonly denied = computed(() => this.total() - this.allowed());
  readonly rfidCards = computed(() => this.list().filter((e) => e.rfid).length);

  findById(id: number): Employee | undefined {
    return this.list().find((e) => e.id === id);
  }

  // True when another employee already uses this value (ignores capital letters and spaces).
  // ownId is the record being edited, so it is not compared with itself.
  isTaken(field: 'employeeId' | 'rfid', value: string, ownId?: number): boolean {
    const wanted = value.trim().toLowerCase();
    return this.list().some((e) => e.id !== ownId && e[field].toLowerCase() === wanted);
  }

  add(employee: Omit<Employee, 'id'>): void {
    const nextId = Math.max(0, ...this.list().map((e) => e.id)) + 1;
    this.list.update((employees) => [...employees, { ...employee, id: nextId }]);
    this.save();
  }

  update(updated: Employee): void {
    this.list.update((employees) => employees.map((e) => (e.id === updated.id ? updated : e)));
    this.save();
  }

  toggleAccess(id: number): void {
    this.list.update((employees) =>
      employees.map((e) =>
        e.id === id
          ? { ...e, accessStatus: e.accessStatus === 'Allowed' ? 'Not Allowed' : 'Allowed' }
          : e,
      ),
    );
    this.save();
  }

  // localStorage keeps the data after a page refresh (there is no backend).
  private load(): Employee[] {
    const saved = localStorage.getItem(STORAGE_KEY);
    return saved ? JSON.parse(saved) : MOCK_EMPLOYEES;
  }

  private save(): void {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(this.list()));
  }
}
