import { Component, input } from '@angular/core';
import { AccessStatus } from '../models/employee';

// Reusable green/red label for the access status.
@Component({
  selector: 'app-status-badge',
  template: `<span class="badge" [class.ok]="status() === 'Allowed'">{{ status() }}</span>`,
})
export class StatusBadge {
  readonly status = input.required<AccessStatus>();
}
