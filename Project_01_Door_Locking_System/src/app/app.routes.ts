import { Routes } from '@angular/router';
import { Dashboard } from './pages/dashboard/dashboard';
import { EmployeeDetails } from './pages/employee-details/employee-details';
import { EmployeeForm } from './pages/employee-form/employee-form';
import { EmployeeList } from './pages/employees/employee-list';
import { AccessHistory } from './pages/history/access-history';

// Which page is shown for which URL. Order matters: 'new' must come before ':id'.
export const routes: Routes = [
  { path: '', component: Dashboard, title: 'Dashboard' },
  { path: 'employees', component: EmployeeList, title: 'Employees' },
  { path: 'employees/new', component: EmployeeForm, title: 'Add employee' },
  { path: 'employees/:id', component: EmployeeDetails, title: 'Employee details' },
  { path: 'employees/:id/edit', component: EmployeeForm, title: 'Edit employee' },
  { path: 'history', component: AccessHistory, title: 'Access history' },
  { path: '**', redirectTo: '' },
];
