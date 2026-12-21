# Mock Data Reference

This directory contains fictional JSON data for products and orders.

## Product Data (`products.json`)
- `product_id`: `PRD-\d{3}` (e.g., `PRD-001`)
- `name`: String
- `stock_quantity`: Integer (>= 0)
- `price`: Float

## Order Data (`orders.json`)
- `order_id`: `ORD-\d{4}` (e.g., `ORD-1001`)
- `status`: One of `processing`, `shipped`, `delivered`, `cancelled`, `delayed`.
- `product_id`: Links to `products.json`.
- `quantity`: Integer (> 0)
- `order_date`: `YYYY-MM-DD`

## Reserved IDs
- `ORD-9999`: Reserved for simulating a tool timeout. Any request involving this ID in the mock service will sleep past the configured timeout.

## Security Note
All data is fictional. No personal identifiable information (PII) is included.
