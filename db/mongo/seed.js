// Seed para el conector NoSQL de DataLens
db = db.getSiblingDB('datalens_demo');

db.user_activity.insertMany([
  {
    userId: 'u_001',
    event: 'login',
    timestamp: new Date('2026-06-01T10:00:00Z'),
    device: { os: 'android', version: '14' },
    country: 'AR'
  },
  {
    userId: 'u_002',
    event: 'purchase',
    timestamp: new Date('2026-06-01T11:30:00Z'),
    amount: 45000,
    currency: 'ARS',
    items: ['teclado', 'mouse'],
    device: { os: 'ios' }              // sin 'version'
  },
  {
    userId: 'u_003',
    event: 'signup',
    ts: 1717236000,                     // otro nombre y tipo para la fecha
    referral: 'instagram',
    metadata: { campaign: 'winter', tags: ['promo', 'new'] }
  },
  {
    user: 'u_004',                      // 'user' en vez de 'userId'
    event: 'page_view',
    url: '/products/monitor',
    sessionId: 'sess_abc',
    durationMs: 3200
  },
  {
    userId: 'u_005',
    event: 'purchase',
    amount: '38000',                    // amount como STRING (dato sucio)
    items: [{ sku: 'aur-usb', qty: 1 }],// items como array de objetos
    device: null                        // null explícito
  }
]);

db.reviews.insertMany([
  { product: 'Teclado mecánico',  rating: 5, comment: 'Excelente', verified: true },
  { product: 'Mouse inalámbrico', rating: 4, votes: { up: 10, down: 1 } },
  { product: 'Monitor 27"',       rating: 3, comment: null, flags: ['slow-shipping'] }
]);

print('Seed Mongo: user_activity=' + db.user_activity.countDocuments() +
      ', reviews=' + db.reviews.countDocuments());