import { Component, computed, inject, input } from '@angular/core';
import { RouterLink } from '@angular/router';
import { AccessService } from '../../services/access.service';
import { EmployeeService } from '../../services/employee.service';
import { StatusBadge } from '../../shared/status-badge';

@Component({
  selector: 'app-employee-details',
  imports: [RouterLink, StatusBadge],
  templateUrl: './employee-details.html',
  styleUrl: './employee-details.css',
})
export class EmployeeDetails {
  // Filled from the URL, for example /employees/3
  readonly id = input.required<string>();

  private readonly store = inject(EmployeeService);
  protected readonly access = inject(AccessService);

  protected readonly employee = computed(() => this.store.findById(Number(this.id())));
}
