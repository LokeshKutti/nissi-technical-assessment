import { Employee } from '../models/employee';

// Sample data. A real system would load this from the attendance database.
export const MOCK_EMPLOYEES: Employee[] = [
  { id: 1, name: 'Arun Kumar', employeeId: 'EMP001', department: 'Engineering', rfid: 'RF10000001', deviceId: 'DEV-01', deviceName: 'Main Entrance', accessStatus: 'Allowed' },
  { id: 2, name: 'Priya Sharma', employeeId: 'EMP002', department: 'HR', rfid: 'RF10000002', deviceId: 'DEV-01', deviceName: 'Main Entrance', accessStatus: 'Allowed' },
  { id: 3, name: 'Mohammed Irfan', employeeId: 'EMP003', department: 'Accounts', rfid: 'RF10000003', deviceId: 'DEV-02', deviceName: 'Office Floor', accessStatus: 'Not Allowed' },
  { id: 4, name: 'Divya Ramesh', employeeId: 'EMP004', department: 'Engineering', rfid: 'RF10000004', deviceId: 'DEV-03', deviceName: 'Server Room', accessStatus: 'Allowed' },
  { id: 5, name: 'Karthik Raja', employeeId: 'EMP005', department: 'Operations', rfid: 'RF10000005', deviceId: 'DEV-02', deviceName: 'Office Floor', accessStatus: 'Allowed' },
  { id: 6, name: 'Sneha Iyer', employeeId: 'EMP006', department: 'HR', rfid: 'RF10000006', deviceId: 'DEV-01', deviceName: 'Main Entrance', accessStatus: 'Not Allowed' },
  { id: 7, name: 'Vignesh Babu', employeeId: 'EMP007', department: 'Operations', rfid: 'RF10000007', deviceId: 'DEV-02', deviceName: 'Office Floor', accessStatus: 'Allowed' },
  { id: 8, name: 'Lakshmi Narayan', employeeId: 'EMP008', department: 'Accounts', rfid: 'RF10000008', deviceId: 'DEV-01', deviceName: 'Main Entrance', accessStatus: 'Allowed' },
];
