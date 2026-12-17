import { Injectable, inject } from '@angular/core';
import { Employee } from '../models/employee';
import { EmployeeService } from './employee.service';
import { ToastService } from './toast.service';

// The "enable / disable access" action, shared by the list and details pages.
@Injectable({ providedIn: 'root' })
export class AccessService {
  private readonly store = inject(EmployeeService);
  private readonly toasts = inject(ToastService);

  confirmToggle(employee: Employee): void {
    const enable = employee.accessStatus === 'Not Allowed';
    if (confirm(`${enable ? 'Enable' : 'Disable'} door access for ${employee.name}?`)) {
      this.store.toggleAccess(employee.id);
      this.toasts.success(`Door access ${enable ? 'enabled' : 'disabled'} for ${employee.name}.`);
    }
  }
}
