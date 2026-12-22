# DO’VEE REST API

The API is mounted at `/api/`. Locally, use `http://127.0.0.1:8000/api/`.
List endpoints are paginated with 20 records per page and return a `results`
array. Search uses `?search=...`; ordering uses `?ordering=...`.

Install production dependencies with `pip install -r requirements.txt`.
For local MySQL development, use `pip install -r requirements-local.txt`.
To install only the API packages directly:

```shell
pip install djangorestframework
pip install djangorestframework-simplejwt
```

## Authentication and permissions

The API accepts existing Django sessions and JWT bearer tokens.

| Resource                               | Anonymous access                                                                                         | Staff access                                                |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| Categories, services, gallery, reviews | Read active categories, active services in active categories, active gallery items, and approved reviews | Read and write all records                                  |
| Appointments and contact messages      | No access                                                                                                | Full CRUD                                                   |
| Business settings                      | Read the first settings record                                                                           | Read and write the first record; create only if none exists |

All writes require a staff account. Session-authenticated unsafe requests
(`POST`, `PUT`, `PATCH`, `DELETE`) must include a valid CSRF token. DRF's
`SessionAuthentication` enforces this automatically. Public website forms are
unchanged.

### JWT

| Method and URL             | Authentication                | Purpose                          |
| -------------------------- | ----------------------------- | -------------------------------- |
| `POST /api/token/`         | Username and password         | Obtain access and refresh tokens |
| `POST /api/token/refresh/` | Refresh token in request body | Obtain a new access token        |
| `POST /api/token/verify/`  | Token in request body         | Verify a token                   |

Obtain a pair:

```http
POST /api/token/
Content-Type: application/json

{"username": "staff-user", "password": "your-password"}
```

```json
{
  "refresh": "<refresh-token>",
  "access": "<access-token>"
}
```

Send the access token on subsequent requests:

```http
Authorization: Bearer <access-token>
```

Refresh and verify examples:

```http
POST /api/token/refresh/
Content-Type: application/json

{"refresh": "<refresh-token>"}
```

```http
POST /api/token/verify/
Content-Type: application/json

{"token": "<access-or-refresh-token>"}
```

Token endpoints have separate request throttles. Access tokens expire after
15 minutes; refresh tokens expire after one day.

## Resource endpoints

For each collection, `GET` lists records, `POST` creates a record, and detail
URLs accept `GET`, `PUT`, `PATCH`, and `DELETE`. Writes require staff
authentication. Public-read filtering is applied before detail lookups, so
anonymous users cannot retrieve inactive or unapproved records by ID.

### Categories

| URL                     | Method                   | Authentication                             |
| ----------------------- | ------------------------ | ------------------------------------------ |
| `/api/categories/`      | `GET`                    | Public; active records only                |
| `/api/categories/`      | `POST`                   | Staff                                      |
| `/api/categories/{id}/` | `GET`                    | Public for active records; otherwise staff |
| `/api/categories/{id}/` | `PUT`, `PATCH`, `DELETE` | Staff                                      |

Search: `?search=gel`; ordering: `?ordering=name` or `?ordering=-display_order`.

```json
{
  "name": "Gel services",
  "description": "Long-wear polish",
  "display_order": 1,
  "is_active": true
}
```

Example response:

```json
{
  "id": 4,
  "name": "Gel services",
  "description": "Long-wear polish",
  "image": null,
  "display_order": 1,
  "is_active": true
}
```

### Services

| URL                   | Method                   | Authentication                               |
| --------------------- | ------------------------ | -------------------------------------------- |
| `/api/services/`      | `GET`                    | Public; active services in active categories |
| `/api/services/`      | `POST`                   | Staff                                        |
| `/api/services/{id}/` | `GET`                    | Public for active services; otherwise staff  |
| `/api/services/{id}/` | `PUT`, `PATCH`, `DELETE` | Staff                                        |

Filters: `?category={category_id}`, `?featured=true`, `?active=true`.
`active=false` can be used by staff to locate inactive entries. Search covers
name and description. Ordering supports `name`, `price`, `duration_minutes`,
and `display_order`. The `slug` is generated by the model and is read-only.

```json
{
  "category": 4,
  "name": "Gel manicure",
  "description": "Gel polish service",
  "duration_minutes": 60,
  "price": "12000.00",
  "is_featured": true,
  "is_active": true
}
```

Example response:

```json
{
  "id": 9,
  "category": 4,
  "name": "Gel manicure",
  "slug": "gel-manicure",
  "description": "Gel polish service",
  "duration_minutes": 60,
  "price": "12000.00",
  "display_order": 0,
  "image_url": "",
  "is_featured": true,
  "is_active": true
}
```

### Appointments

| URL                       | Method                          | Authentication |
| ------------------------- | ------------------------------- | -------------- |
| `/api/appointments/`      | `GET`, `POST`                   | Staff          |
| `/api/appointments/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Staff          |

Filters: `?status=pending` and `?date=2027-01-15`. Customer details are never
publicly accessible. Home-service appointments require an address.

```json
{
  "service": 9,
  "customer_name": "Ari Client",
  "email": "ari@example.com",
  "phone": "+2348000000000",
  "location": "home",
  "address": "Lagos",
  "preferred_date": "2027-01-15",
  "preferred_time": "10:30:00",
  "message": ""
}
```

Example response:

```json
{
  "id": 12,
  "service": 9,
  "location": "home",
  "address": "Lagos",
  "customer_name": "Ari Client",
  "email": "ari@example.com",
  "phone": "+2348000000000",
  "preferred_date": "2027-01-15",
  "preferred_time": "10:30:00",
  "message": "",
  "status": "pending",
  "created_at": "2026-12-16T15:00:00Z"
}
```

### Gallery

| URL                  | Method                   | Authentication                           |
| -------------------- | ------------------------ | ---------------------------------------- |
| `/api/gallery/`      | `GET`                    | Public; active items only                |
| `/api/gallery/`      | `POST`                   | Staff                                    |
| `/api/gallery/{id}/` | `GET`                    | Public for active items; otherwise staff |
| `/api/gallery/{id}/` | `PUT`, `PATCH`, `DELETE` | Staff                                    |

Provide either an uploaded `image` (multipart form data) or `image_url`.
Ordering supports `title` and `display_order`.

```json
{
  "title": "Soft pink set",
  "image_url": "https://example.com/nails.webp",
  "category": "basic_care",
  "alt_text": "Soft pink nails",
  "display_order": 1,
  "is_active": true
}
```

Example response:

```json
{
  "id": 7,
  "title": "Soft pink set",
  "image": null,
  "image_url": "https://example.com/nails.webp",
  "category": "basic_care",
  "alt_text": "Soft pink nails",
  "display_order": 1,
  "is_active": true
}
```

### Reviews

| URL                  | Method                   | Authentication                               |
| -------------------- | ------------------------ | -------------------------------------------- |
| `/api/reviews/`      | `GET`                    | Public; approved reviews only                |
| `/api/reviews/`      | `POST`                   | Staff                                        |
| `/api/reviews/{id}/` | `GET`                    | Public for approved reviews; otherwise staff |
| `/api/reviews/{id}/` | `PUT`, `PATCH`, `DELETE` | Staff                                        |

Filter with `?approved=true`; search covers `customer_name`. Ordering supports
`customer_name`, `rating`, and `created_at`.

```json
{
  "customer_name": "Ari Client",
  "rating": 5,
  "message": "Beautiful work",
  "is_approved": true
}
```

Example response:

```json
{
  "id": 3,
  "customer_name": "Ari Client",
  "rating": 5,
  "message": "Beautiful work",
  "is_approved": true,
  "created_at": "2026-12-16T15:00:00Z"
}
```

### Contact messages

| URL                           | Method                          | Authentication |
| ----------------------------- | ------------------------------- | -------------- |
| `/api/contact-messages/`      | `GET`, `POST`                   | Staff          |
| `/api/contact-messages/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Staff          |

Search covers `subject` and `email`. Contact details and message contents are
staff-only.

```json
{
  "name": "Ari Client",
  "email": "ari@example.com",
  "phone": "+2348000000000",
  "subject": "Booking question",
  "message": "Can I book this week?",
  "is_read": false
}
```

Example response:

```json
{
  "id": 5,
  "name": "Ari Client",
  "email": "ari@example.com",
  "phone": "+2348000000000",
  "subject": "Booking question",
  "message": "Can I book this week?",
  "created_at": "2026-12-16T15:00:00Z",
  "is_read": false
}
```

### Business settings

| URL                            | Method                   | Authentication                                    |
| ------------------------------ | ------------------------ | ------------------------------------------------- |
| `/api/business-settings/`      | `GET`                    | Public; returns at most the first settings record |
| `/api/business-settings/`      | `POST`                   | Staff; only when no settings record exists        |
| `/api/business-settings/{id}/` | `GET`                    | Public for the first settings record              |
| `/api/business-settings/{id}/` | `PUT`, `PATCH`, `DELETE` | Staff                                             |

```json
{
  "business_name": "DO’VEE",
  "tagline": "Building the uniqueness in beauty.",
  "about": "",
  "currency_symbol": "₦",
  "phone": "+2348000000000",
  "email": "hello@example.com",
  "address": "Lagos",
  "booking_note": ""
}
```

Example response:

```json
{
  "id": 1,
  "business_name": "DO’VEE",
  "tagline": "Building the uniqueness in beauty.",
  "about": "",
  "currency_symbol": "₦",
  "phone": "+2348000000000",
  "email": "hello@example.com",
  "address": "Lagos",
  "opening_hours": "",
  "instagram_url": "",
  "tiktok_url": "",
  "facebook_url": "",
  "whatsapp_url": "",
  "hero_image_url": "",
  "booking_note": "",
  "updated_at": "2026-12-16T15:00:00Z"
}
```

## Postman and session-authentication testing

1. Use `POST /api/token/` with the staff username and password, then set the
   collection's Authorization type to **Bearer Token** and paste the access
   token. Refresh it with `POST /api/token/refresh/`.
2. To use the existing dashboard session instead, sign in at
   `/dashboard/login/` in Postman and retain its `sessionid` cookie. For
   mutations, also retain the `csrftoken` cookie and send its value in the
   `X-CSRFToken` header.
3. Use `GET /api/` to inspect the browsable API root. Use `?page=2` to navigate
   paginated collections.

Anonymous requests are limited to 100 per day, authenticated requests to
1,000 per day, and token endpoints have their own per-minute limits.

## Production security checklist

- Serve the API only over HTTPS. In production, set `DEBUG=False`, configure
  `ALLOWED_HOSTS`, and keep `SECRET_KEY` and database credentials in the
  deployment environment rather than source control.
- Set secure session and CSRF cookie options for HTTPS, and configure
  `CSRF_TRUSTED_ORIGINS` only for the site's real origins.
- DRF throttling uses Django's configured cache. Use a shared cache such as
  Redis in a multi-worker deployment so rate limits apply across workers.
- If a separate browser frontend needs cross-origin access, configure CORS with
  an explicit origin allowlist; do not allow every origin with credentials.
- Keep appointment and contact-message endpoints staff-only, use staff
  accounts with strong passwords, and rotate tokens if staff access changes.
- Back up the database and uploaded media; monitor `401`, `403`, and `429`
  responses for unexpected access patterns.
