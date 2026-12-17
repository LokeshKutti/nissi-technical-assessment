import { Component, computed, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { DEPARTMENTS } from '../../data/departments';
import { AccessService } from '../../services/access.service';
import { EmployeeService } from '../../services/employee.service';
import { StatusBadge } from '../../shared/status-badge';

@Component({
  selector: 'app-employee-list',
  imports: [FormsModule, RouterLink, StatusBadge],
  templateUrl: './employee-list.html',
  styleUrl: './employee-list.css',
})
export class EmployeeList {
  protected readonly store = inject(EmployeeService);
  protected readonly access = inject(AccessService);
  protected readonly departments = DEPARTMENTS;

  // What the admin has typed or selected. '' means "no filter".
  protected readonly search = signal('');
  protected readonly department = signal('');
  protected readonly status = signal('');

  // Recalculated whenever the employees or any filter changes.
  protected readonly filtered = computed(() => {
    const text = this.search().trim().toLowerCase();

    return this.store.employees().filter(
      (e) =>
        (e.name.toLowerCase().includes(text) || e.employeeId.toLowerCase().includes(text)) &&
        (!this.department() || e.department === this.department()) &&
        (!this.status() || e.accessStatus === this.status()),
    );
  });

  protected clearFilters(): void {
    this.search.set('');
    this.department.set('');
    this.status.set('');
  }
}
