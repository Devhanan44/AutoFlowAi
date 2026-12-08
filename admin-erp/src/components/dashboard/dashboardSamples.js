export const sampleVehicles = [
  {
    id: 'sample-vehicle-1',
    plate_number: 'AB-1234',
    driver_name: 'Ahmed Khan',
    location: 'Main Boulevard, Lahore',
    status: 'Moving',
    zone: 'Within Zone',
    last_update: '14:28',
    fuel_level: 68,
    speed: 52,
    latitude: 31.5204,
    longitude: 74.3587,
  },
  {
    id: 'sample-vehicle-2',
    plate_number: 'LE-7721',
    driver_name: 'Bilal Hussain',
    location: 'DHA Phase 5, Lahore',
    status: 'On Trip',
    zone: 'Within Zone',
    last_update: '14:26',
    fuel_level: 42,
    speed: 38,
    latitude: 31.4697,
    longitude: 74.2728,
  },
  {
    id: 'sample-vehicle-3',
    plate_number: 'TR-4402',
    driver_name: 'Sami Ullah',
    location: 'Raiwind Road, Lahore',
    status: 'Alert',
    zone: 'Outside Zone',
    last_update: '14:22',
    fuel_level: 36,
    speed: 48,
    latitude: 31.5508,
    longitude: 74.3436,
  },
  {
    id: 'sample-vehicle-4',
    plate_number: 'PK-8210',
    driver_name: 'Faisal Iqbal',
    location: 'Gulberg, Lahore',
    status: 'Idle',
    zone: 'Within Zone',
    last_update: '14:20',
    fuel_level: 76,
    speed: 0,
    latitude: 31.4821,
    longitude: 74.412,
  },
]

export const sampleZones = [
  {
    id: 'sample-zone-1',
    name: 'Authorized Delivery Zone',
    coordinates: [
      [31.536, 74.31],
      [31.548, 74.39],
      [31.48, 74.41],
      [31.465, 74.34],
    ],
  },
]

export const sampleAlerts = [
  {
    id: 'sample-alert-1',
    title: 'Geofence breach',
    detail: 'Vehicle TR-4402 exited the authorized delivery zone.',
    severity: 'critical',
    time: '14:26',
  },
  {
    id: 'sample-alert-2',
    title: 'Harsh braking detected',
    detail: 'Vehicle LE-7721 reported a sudden speed reduction.',
    severity: 'warning',
    time: '14:18',
  },
  {
    id: 'sample-alert-3',
    title: 'Route deviation',
    detail: 'Vehicle AB-1234 is 4.2 km from its planned route.',
    severity: 'info',
    time: '13:52',
  },
]

export const sampleKpis = [
  { label: 'Total fleet', value: '48', description: 'Vehicles across 6 operating zones', icon: 'fleet', tone: 'blue' },
  { label: 'Active vehicles', value: '46', description: '96% of fleet reporting', icon: 'active', tone: 'green' },
  { label: 'Open exceptions', value: '3', description: '2 critical · 1 warning', icon: 'alert', tone: 'red' },
  { label: 'On-time delivery', value: '94%', description: 'Up 4% over the last 7 days', icon: 'delivery', tone: 'violet' },
]
