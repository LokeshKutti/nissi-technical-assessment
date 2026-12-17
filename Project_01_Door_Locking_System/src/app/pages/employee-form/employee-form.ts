import { Component, OnInit, inject, input, signal } from '@angular/core';
import { AbstractControl, FormBuilder, ReactiveFormsModule, ValidationErrors, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { DEPARTMENTS } from '../../data/departments';
import { AccessStatus, Employee } from '../../models/employee';
import { EmployeeService } from '../../services/employee.service';
import { ToastService } from '../../services/toast.service';

// One form used for both "Add employee" and "Edit employee".
@Component({
  selector: 'app-employee-form',
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './employee-form.html',
  styleUrl: './employee-form.css',
})
export class EmployeeForm implements OnInit {
  // Filled from the URL (/employees/3/edit). Empty when adding.
  readonly id = input<string>();

  private readonly store = inject(EmployeeService);
  private readonly toasts = inject(ToastService);
  private readonly router = inject(Router);

  protected readonly departments = DEPARTMENTS;
  protected existing?: Employee;
  protected readonly saving = signal(false);

  // Required, and not only spaces.
  private readonly required = [Validators.required, Validators.pattern(/.*\S.*/)];

  protected readonly form = inject(FormBuilder).nonNullable.group({
    name: ['', this.required],
    employeeId: ['', [...this.required, (c: AbstractControl) => this.unique('employeeId', c)]],
    department: ['', this.required],
    rfid: ['', [...this.required, (c: AbstractControl) => this.unique('rfid', c)]],
    deviceId: ['', this.required],
    deviceName: ['', this.required],
    accessStatus: ['Allowed' as AccessStatus, Validators.required],
  });

  ngOnInit(): void {
    if (this.id()) {
      this.existing = this.store.findById(Number(this.id()));
      if (this.existing) {
        this.form.patchValue(this.existing);
      }
    }
  }

  // The message to show under a field, or '' when there is nothing to show.
  protected error(field: keyof typeof this.form.controls): string {
    const control = this.form.controls[field];
    if (!control.touched || !control.errors) {
      return '';
    }
    return control.errors['taken'] ? 'This value is already used by another employee.' : 'This field is required.';
  }

  protected save(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      this.toasts.error('Please fix the highlighted fields.');
      return;
    }

    this.saving.set(true);
    // There is no server, so a short delay stands in for the save request.
    setTimeout(() => this.persist(), 500);
  }

  private persist(): void {
    const value = this.form.getRawValue();
    const employee = {
      ...value,
      name: value.name.trim(),
      employeeId: value.employeeId.trim(),
      rfid: value.rfid.trim(),
      deviceId: value.deviceId.trim(),
      deviceName: value.deviceName.trim(),
    };

    if (this.existing) {
      this.store.update({ ...employee, id: this.existing.id });
      this.toasts.success(`${employee.name} was updated.`);
    } else {
      this.store.add(employee);
      this.toasts.success(`${employee.name} was added.`);
    }
    this.router.navigate(['/employees']);
  }

  private unique(field: 'employeeId' | 'rfid', control: AbstractControl): ValidationErrors | null {
    return this.store.isTaken(field, control.value, this.existing?.id) ? { taken: true } : null;
  }
}
