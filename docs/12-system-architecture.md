# Storefront system architecture

This project is a small, same-origin Django storefront on top of the existing Django REST Framework API. It is deliberately a modular monolith: one deployable application keeps the first release easy to operate, while clear app and API boundaries leave room to scale without prematurely adding distributed systems.

## 1. System overview

```text
Browser
  ├─ Django-rendered shell + static CSS/JS (WhiteNoise or CDN)
  └─ Same-origin JSON requests
       ├─ /auth/*       Djoser + SimpleJWT
       └─ /store/*      DRF viewsets
                           ├─ Core identity (core.User)
                           ├─ Catalog (Product, Collection, ProductImage)
                           ├─ Basket (Cart, CartItem)
                           └─ Orders (Order, OrderItem)
                                  │
                     SQLite locally → managed SQL database in production
                                  │
                     Redis cache / Celery broker (optional today)
```

The browser is not trusted: API serializers, authentication, and permissions remain the source of truth. Product search, filtering, and pagination run on the server. The first release intentionally stays on one Django codebase and uses the existing API rather than duplicating business rules in a separate frontend service.

### Runtime boundaries

| Boundary | Responsibility | Current implementation |
|---|---|---|
| Presentation | Responsive catalog, account forms, basket, accessible interactions | `core/templates/index.html`, `core/static/core/` |
| Identity | Registration, JWT issue/refresh, user profile | Djoser + SimpleJWT under `/auth/` |
| Catalog | Product and collection reads; staff writes; filtering and pagination | `store/` DRF viewsets |
| Commerce | Anonymous cart IDs and authenticated order creation | `Cart`, `CartItem`, `Order`, `OrderItem` |
| Persistence | Relational constraints and durable records | SQLite by default; MySQL option in shared settings |
| Async/cache | Slow notifications, cache-backed reads | Celery and Redis are optional configuration |
| Static/media | Versioned UI assets and uploaded product images | WhiteNoise/static files; local media in development |

## 2. Repository and UI structure

```text
core/
  templates/index.html             Storefront document and accessible component landmarks
  static/core/styles.css           Design tokens, responsive layout, components, motion preferences
  static/core/storefront.js        API client, catalog state, auth, bag and checkout interactions
  models.py                        Custom Django User
  serializers.py                   Djoser user representations
store/
  models.py                        Catalog, customer, cart, order and review records
  serializers.py                   Request/response validation and order creation
  views.py                         API behavior, permissions, query optimization
  filters.py                       Catalog filters
  pagination.py                    API page size
  urls.py                          Versionless `/store/` route registrations
storefront/
  settings/common.py               Shared runtime and optional services
  settings/dev.py                  Local development
  settings/prod.py                 Production security and environment configuration
  urls.py                          Root route composition
docs/
  12-system-architecture.md        System map, data model, endpoint map and scale plan
```

The storefront is a small progressively enhanced page: the document provides semantic landmarks, API responses populate the product grid, and the browser applies a system-scaled base font (`clamp`) with responsive type sizes. Product photos come from the API when available; products without a photo use a restrained category-coloured initial rather than fabricated imagery. Keyboard focus, a skip link, live result announcements, labeled controls, reduced-motion support, and mobile layouts are built in. There is no client-side framework or third-party runtime dependency.

## 3. Data model

The Django models are the schema source of truth. This is the current relational model, not a second hand-maintained schema:

| Model | Important fields and relationships |
|---|---|
| `core.User` | Django `AbstractUser`; unique email; one row per account |
| `store.Customer` | One-to-one `user`; phone, birth date, membership; created for new users by the existing user signal |
| `store.Collection` | Title; optional featured product |
| `store.Product` | Title, unique-intended slug, description, decimal unit price, inventory, collection FK, promotion M2M, last update |
| `store.ProductImage` | Product FK and validated uploaded image |
| `store.Promotion` | Description and discount |
| `store.Cart` | UUID primary key and creation time; not currently associated with an account |
| `store.CartItem` | Cart FK, product FK, quantity; unique cart/product pair |
| `store.Order` | Customer FK, placed time, payment status |
| `store.OrderItem` | Order FK, product FK, quantity, unit-price snapshot |
| `store.Address` | Customer FK, street and city |
| `store.Review` | Product FK, display name, description and date |

Money uses `DecimalField`; order items snapshot the product's price so later catalog changes do not rewrite historical line prices. For a production launch, add database-enforced unique constraints for product slug and cart/product, positive quantity and price checks, indexed lookup fields, order currency/address snapshots, and ownership/audit fields through reviewed migrations. Validate those constraints against existing data before deploying migrations.

## 4. API surface

The current API is rooted at `/store/`; authentication routes are rooted at `/auth/`. DRF supplies JSON plus browsable API representations.

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| `GET` | `/store/products/` | Paginated catalog; `search`, `collection_id`, price filters, and `ordering` | Public |
| `GET` | `/store/products/{id}/` | Product details | Public |
| `POST` / `GET` | `/store/products/{id}/reviews/` | Read or add reviews | Public in the current API |
| `GET` | `/store/collections/` | Browse collections and product counts | Public |
| `POST` | `/store/carts/` | Create an anonymous cart | Public |
| `GET` / `DELETE` | `/store/carts/{uuid}/` | Retrieve or delete a cart | Public in the current API |
| `GET` / `POST` | `/store/carts/{uuid}/items/` | Read or add cart lines | Public in the current API |
| `PATCH` / `DELETE` | `/store/carts/{uuid}/items/{id}/` | Change quantity or remove a line | Public in the current API |
| `POST` | `/store/orders/` | Create an order from a cart | Authenticated |
| `GET` | `/store/orders/`, `/store/orders/{id}/` | Read the caller's orders | Authenticated |
| `POST` | `/auth/users/` | Register a user | Public |
| `POST` | `/auth/jwt/create/` | Obtain access and refresh tokens | Public |
| `POST` | `/auth/jwt/refresh/` | Refresh an access token | Public |
| `GET` | `/auth/users/me/` | Read current user | Authenticated |

The UI stores its short-lived access token in tab-scoped `sessionStorage` to match this API's JWT-header contract; the cart UUID is kept in `localStorage` so a guest can keep a bag between visits. Before a public launch, use an HttpOnly, Secure, SameSite cookie-backed session or a backend-for-frontend token exchange, and bind carts to an owner/guest session with server-side authorization. Never treat a cart UUID as an authorization secret.

## 5. Production topology and scale path

The checked-in configuration is a learning/MVP foundation, not evidence that a single SQLite deployment can serve a million concurrent users. Capacity must be measured for the chosen workload and deployment. An incremental production path:

1. **Production baseline:** managed PostgreSQL (or the currently configured MySQL engine), automated migrations and backups, TLS-only ingress, strong environment-injected secrets, health checks, structured centralized logs, error reporting, and immutable static assets served through a CDN. Set explicit resource limits and test restore procedures.
2. **Protect commerce invariants:** make carts account/session-owned, validate inventory and price server-side, lock/decrement inventory atomically at order placement, use idempotency keys, and integrate a payment provider using signed webhooks. Do not mark an order paid based on a browser response.
3. **Scale reads and writes:** add measured indexes and query plans; pool database connections; keep API pages bounded; use Redis for targeted, invalidatable catalog caching and rate limiting. Run multiple stateless Django web workers behind a load balancer.
4. **Offload slow work:** run Celery workers for email, image processing and post-order events; use a durable broker, retries with backoff, dead-letter handling and idempotent tasks. Use object storage/CDN for product media.
5. **Only when evidence requires it:** add a search service for advanced relevance, read replicas for catalog load, partition/archive high-volume event/order data, or split independently operated domains behind stable API contracts.

Use the existing Locust scenarios as a starting point for realistic browse/search/cart traffic. Establish p95/p99 latency, error-rate, saturation, and database connection budgets before selecting worker counts or claiming a capacity target. Load-test critical checkout and payment paths in a safe staging environment.

## 6. Launch checklist / known gaps

- The demo's anonymous cart endpoints are not ownership-protected; UUIDs are identifiers, not access control.
- The order endpoint creates a pending order but does not charge a payment method, reserve/decrement inventory, or guarantee request idempotency. The UI explicitly reports that payment is pending.
- Product slugs are not declared unique in the current model, and production database indexes/constraints need a data-aware migration.
- `SECRET_KEY` and `ALLOWED_HOSTS` are required from the production environment. Enable HTTPS with `USE_HTTPS=1`; only enable trusted proxy headers when the ingress strips and sets `X-Forwarded-Proto` reliably. Enable HSTS subdomains/preload only after confirming every affected hostname is HTTPS-ready.
- Add browser/API integration tests for registration, catalog filters, cart mutations, and checkout before enabling customer traffic.
