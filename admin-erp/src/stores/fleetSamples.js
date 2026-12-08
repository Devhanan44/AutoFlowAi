const vehicleModels = [
  { brand: 'Peterbilt', name: '579', category: 'Heavy' },
  { brand: 'Caterpillar', name: 'Excavator', category: 'Trailer' },
  { brand: 'Freightliner', name: 'Cascadia', category: 'Hauler' },
  { brand: 'Toyota', name: 'Hilux', category: 'Utility' },
  { brand: 'Isuzu', name: 'N-Series', category: 'Light truck' },
]
const locations = ['Warehouse B', 'Job Site C', 'Warehouse D', 'North Depot', 'South Yard']
const operators = ['John D.', 'Site C Team', 'Nora K.', 'Field Operations']

export function createSampleVehicles() {
  return Array.from({ length: 250 }, (_, index) => {
    const model = vehicleModels[index % vehicleModels.length]
    return {
      id: `demo-v-${String(index + 1).padStart(3, '0')}`,
      name: model.name,
      brand: model.brand,
      model_year: 2022 + (index % 4),
      plate_number: `AF-${String(index + 1).padStart(4, '0')}`,
      chassis_no: `DEMO-CH-${String(index + 1).padStart(5, '0')}`,
      category: model.category,
      seats: 2 + (index % 6),
      transmission: 'Automatic',
      base_rate_per_day: 15000 + (index % 12) * 1000,
      current_mileage: 12000 + index * 190,
      status: index < 230 ? 'available' : index < 245 ? 'maintenance' : 'inactive',
      location: locations[index % locations.length],
      operator_name: operators[index % operators.length],
      last_service_date: `2026-${String(8 + (index % 4)).padStart(2, '0')}-15`,
      next_service_due: index < 15 ? '2026-12-01' : `2027-${String(1 + (index % 10)).padStart(2, '0')}-15`,
      latitude: 31.46 + ((index * 17) % 70) / 1000,
      longitude: 74.30 + ((index * 23) % 100) / 1000,
    }
  })
}

export function createSampleAssets() {
  return Array.from({ length: 75 }, (_, index) => ({
    id: `demo-a-${String(index + 1).padStart(3, '0')}`,
    asset_code: `A${String(index + 1).padStart(3, '0')}`,
    name: ['Forklift', 'Generator', 'Loader', 'Pressure washer', 'Fuel bowser'][index % 5],
    category: ['Equipment', 'Power', 'Earthmoving', 'Workshop'][index % 4],
    make: ['Caterpillar', 'Toyota', 'Atlas Copco', 'Komatsu'][index % 4],
    model: `Series ${100 + (index % 20)}`,
    status: index < 60 ? 'in_field' : index < 72 ? 'operational' : 'inactive',
    location: locations[index % locations.length],
    assigned_to: operators[index % operators.length],
    last_service_date: `2026-${String(8 + (index % 4)).padStart(2, '0')}-10`,
    next_service_due: index < 3 ? '2026-12-01' : `2027-${String(1 + (index % 10)).padStart(2, '0')}-10`,
    latitude: 31.46 + ((index * 19) % 70) / 1000,
    longitude: 74.30 + ((index * 29) % 100) / 1000,
  }))
}
