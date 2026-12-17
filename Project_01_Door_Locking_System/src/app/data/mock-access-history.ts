export interface AccessRecord {
  employeeName: string;
  employeeId: string;
  time: string;
  result: 'Granted' | 'Denied';
  deviceName: string;
}

// Sample records, newest first. A real system would receive these from the door controller.
export const MOCK_ACCESS_HISTORY: AccessRecord[] = [
  { employeeName: 'Arun Kumar', employeeId: 'EMP001', time: '2026-12-14T09:02:00', result: 'Granted', deviceName: 'Main Entrance' },
  { employeeName: 'Mohammed Irfan', employeeId: 'EMP003', time: '2026-12-14T08:57:00', result: 'Denied', deviceName: 'Office Floor' },
  { employeeName: 'Priya Sharma', employeeId: 'EMP002', time: '2026-12-14T08:51:00', result: 'Granted', deviceName: 'Main Entrance' },
  { employeeName: 'Divya Ramesh', employeeId: 'EMP004', time: '2026-12-14T08:45:00', result: 'Granted', deviceName: 'Server Room' },
  { employeeName: 'Sneha Iyer', employeeId: 'EMP006', time: '2026-12-11T18:10:00', result: 'Denied', deviceName: 'Main Entrance' },
  { employeeName: 'Karthik Raja', employeeId: 'EMP005', time: '2026-12-11T09:15:00', result: 'Granted', deviceName: 'Office Floor' },
  { employeeName: 'Vignesh Babu', employeeId: 'EMP007', time: '2026-12-11T09:04:00', result: 'Granted', deviceName: 'Office Floor' },
  { employeeName: 'Lakshmi Narayan', employeeId: 'EMP008', time: '2026-12-11T08:58:00', result: 'Granted', deviceName: 'Main Entrance' },
];
