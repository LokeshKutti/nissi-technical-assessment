export type AccessStatus = 'Allowed' | 'Not Allowed';

export interface Employee {
  id: number;
  name: string;
  employeeId: string;
  department: string;
  rfid: string;
  deviceId: string;
  deviceName: string;
  accessStatus: AccessStatus;
}
