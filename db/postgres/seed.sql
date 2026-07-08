-- Seed para el conector SQL de DataLens
CREATE TABLE customers (
    id          SERIAL PRIMARY KEY,
    full_name   VARCHAR(120) NOT NULL,
    email       VARCHAR(160) UNIQUE NOT NULL,
    country     VARCHAR(2),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE products (
    id           SERIAL PRIMARY KEY,
    name         VARCHAR(160) NOT NULL,
    category     VARCHAR(80),
    price_cents  INTEGER NOT NULL,
    stock        INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE orders (
    id           SERIAL PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers(id),
    status       VARCHAR(20) NOT NULL DEFAULT 'pending',
    total_cents  INTEGER NOT NULL DEFAULT 0,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE order_items (
    id               SERIAL PRIMARY KEY,
    order_id         INTEGER NOT NULL REFERENCES orders(id),
    product_id       INTEGER NOT NULL REFERENCES products(id),
    quantity         INTEGER NOT NULL,
    unit_price_cents INTEGER NOT NULL
);

INSERT INTO customers (full_name, email, country) VALUES
  ('Ana Gómez',     'ana@example.com',   'AR'),
  ('Bruno Silva',   'bruno@example.com', 'BR'),
  ('Carla Núñez',   'carla@example.com', 'AR'),
  ('Diego Ramírez', 'diego@example.com', 'MX'),
  ('Elena Fassi',   'elena@example.com', 'IT');

INSERT INTO products (name, category, price_cents, stock) VALUES
  ('Teclado mecánico',  'perifericos', 45000,  30),
  ('Mouse inalámbrico', 'perifericos', 22000,  50),
  ('Monitor 27" 144Hz', 'monitores',   320000, 12),
  ('Auriculares USB',   'audio',       38000,  25),
  ('Webcam 1080p',      'video',       27000,  0);

INSERT INTO orders (customer_id, status, total_cents) VALUES
  (1, 'paid',      67000),
  (1, 'pending',   320000),
  (2, 'paid',      38000),
  (3, 'shipped',   44000),
  (4, 'cancelled', 27000);

INSERT INTO order_items (order_id, product_id, quantity, unit_price_cents) VALUES
  (1, 1, 1, 45000),
  (1, 2, 1, 22000),
  (2, 3, 1, 320000),
  (3, 4, 1, 38000),
  (4, 2, 2, 22000),
  (5, 5, 1, 27000);