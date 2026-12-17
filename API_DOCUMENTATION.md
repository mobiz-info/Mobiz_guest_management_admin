# Mobiz Guest Management — Tenant & Building Security Mobile API Guide

This guide describes the API workflow implemented for the **Tenant Mobile App** and **Building Security Mobile App**.

## 1. Server and authentication

- Base URL: `http(s)://<your-server-host>/api/`
- Swagger UI: `http(s)://<your-server-host>/api/docs/`
- OpenAPI JSON: `http(s)://<your-server-host>/api/schema/`
- Authentication: JWT Bearer token.
- Header for protected requests: `Authorization: Bearer <access_token>`
- JSON requests: `Content-Type: application/json`
- For guest photo uploads, send `multipart/form-data`.

The schema builds its server URL from the incoming request host. Use the exact base URL shown by the deployed `/api/schema/` response. Do not assume port `8084` or port `80`; confirm which port/reverse-proxy route is configured on the server.

Most Mobiz endpoints return:
```json
{
  "success": true,
  "message": "Operation successful.",
  "data": {}
}
```
Validation and business errors generally return:
```json
{
  "success": false,
  "message": "Request could not be completed.",
  "errors": {
    "field_name": ["Reason"]
  }
}
```

## Browser admin login and CSRF (deployment)

The browser portal login at `/login/` uses Django session authentication and CSRF protection. It is separate from the mobile JWT endpoints above. Do not remove CSRF middleware or exempt the login form. Configure `CSRF_TRUSTED_ORIGINS` on the server with the exact public origin (scheme, host and port), for example `http://68.183.94.11:8084` for the URL shown in the reported 403 screenshot. Prefer HTTPS for production. If HTTPS terminates at a reverse proxy, set `USE_X_FORWARDED_PROTO=True` only when that trusted proxy overwrites `X-Forwarded-Proto`. Keep secure-cookie flags enabled only when serving the site over HTTPS. The login page now explicitly ensures the CSRF cookie is issued.

The Swagger/OpenAPI endpoint documents request bodies and the common success/error response envelopes. Check `/api/schema/` after deployment; the API docs page at `/api/docs/` reads this live schema.

## 2. Login

### Tenant login
`POST /tenant/auth/login/`

### Security login
`POST /security/auth/login/`

Both accept:
```json
{
  "username": "account-username-or-email",
  "password": "account-password"
}
```

Successful login returns `data.access`, `data.refresh`, and `data.user`. Store the access token securely on the device. Send it in the Bearer header for all protected endpoints. Refresh an expired access token using `POST /auth/token/refresh/` with:
```json
{"refresh": "<refresh-token>"}
```

Use the role-specific login endpoint. Tenant credentials must not be used for Security login and Security credentials must not be used for Tenant login.

## 3. Tenant Mobile App

All Tenant endpoints below require a Tenant JWT. Records are scoped to the authenticated Tenant and their active unit allocations.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/tenant/auth/me/` | Tenant profile |
| PATCH | `/tenant/profile/` | Update profile |
| GET | `/tenant/units/` | Active allocated units |
| GET | `/tenant/dashboard/` | Dashboard statistics |
| POST | `/tenant/guest-visits/advance/` | Create advance booking |
| GET | `/tenant/guest-visits/` | List own guest visits; supports `?search=`, `?status=`, `?visit_type=`, `?date_from=`, `?date_to=` |
| GET | `/tenant/guest-visits/pending-approvals/` | Pending requests awaiting Tenant action |
| POST | `/tenant/guest-visits/{id}/approve/` | Approve a walk-in |
| POST | `/tenant/guest-visits/{id}/reject/` | Reject a walk-in |
| GET | `/tenant/guest-visits/{id}/` | Visit details |
| GET | `/tenant/guest-visits/history/` | Visit history |
| GET | `/tenant/gate-passes/` | Own approved Gate Passes |
| GET | `/tenant/gate-passes/{id}/` | Gate Pass details by ID |
| GET | `/tenant/gate-passes/by-code/{code}/` | Gate Pass details by code |
| GET | `/tenant/visitors/active/` | Active visitors |
| GET | `/tenant/notifications/` | Notifications |
| GET | `/tenant/notifications/unread-count/` | Unread count |
| POST | `/tenant/notifications/{id}/read/` | Mark one notification read |
| POST | `/tenant/notifications/mark-all-read/` | Mark all notifications read |

### Advance guest booking

`POST /tenant/guest-visits/advance/`

Required JSON fields:
```json
{
  "unit": 12,
  "guest_name": "Alex Thomas",
  "guest_mobile_number": "9876543210",
  "purpose_of_visit": 3,
  "visit_date": "2026-12-20"
}
```

Optional fields: `visit_time`, `vehicle_details`, `additional_visitors`, `accompanying_people` (array of `{ "name": "...", "mobile_number": "..." }`), `notes`, and `guest_photo` (file).

The `unit` must be actively allocated to the logged-in Tenant. Advance bookings created by the Tenant are auto-approved and a Gate Pass / QR data is returned immediately.

### Walk-in approval

Walk-ins are registered by Building Security, not by Tenant. Tenant app should call `GET /tenant/guest-visits/pending-approvals/` to display requests (including Security-registered walk-ins). Approve with `POST /tenant/guest-visits/{id}/approve/` or reject with `POST /tenant/guest-visits/{id}/reject/`. Approval creates the Gate Pass and QR data. A Tenant cannot approve another Tenant's visit or process an advance booking through these approval endpoints.

`POST /tenant/guest-visits/walk-in/` is not a resident registration flow; Security registers walk-ins through `/security/guest-visits/walk-in/`.

## 4. Building Security Mobile App

All Security endpoints below require a JWT from `/security/auth/login/`. Access is limited to the active Building Security account's assigned Building. Tenant accounts are not authorized to call Security endpoints.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/security/auth/me/` | Security profile and assigned Building |
| GET | `/security/tenants/` | Tenants and units in assigned Building |
| POST | `/security/guest-visits/walk-in/` | Register a walk-in for Tenant approval |
| POST | `/security/verify/` | Verify Gate Pass / QR reference |
| POST | `/security/check-in/` | Check in an approved visitor |
| POST | `/security/check-out/` | Check out an active visitor |
| POST | `/security/return-id-card/` | Record original ID card return |
| POST | `/security/return-id-tag/` | Record ID tag return |
| GET | `/security/visitors/active/` | Active visitors in assigned Building |
| GET | `/security/visitors/history/` | Visitor history in assigned Building |
| GET | `/security/notifications/` | Security notifications |
| GET | `/security/notifications/unread-count/` | Unread count |
| POST | `/security/notifications/{id}/read/` | Mark one notification read |
| POST | `/security/notifications/mark-all-read/` | Mark all notifications read |

### Get Tenant and Unit choices

`GET /security/tenants/`

Optional search query: `?search=<tenant-name-or-mobile-or-unit>`

Returns only active Tenants and their active Units in the authenticated Security user's assigned Building. Use returned `tenant_id` and `unit_id` when registering a walk-in.

### Register walk-in

`POST /security/guest-visits/walk-in/`

Required JSON fields:
```json
{
  "tenant": 4,
  "unit": 12,
  "guest_name": "Alex Thomas",
  "guest_mobile_number": "9876543210",
  "purpose_of_visit": 3,
  "visit_date": "2026-12-14"
}
```

Optional fields: `visit_time`, `vehicle_details`, `additional_visitors`, `accompanying_people`, `notes`, and `guest_photo`.

The selected Tenant must have an active allocation to the selected Unit, and the Unit must belong to the Security user's assigned Building. The request is created as `pending` with `tenant_approval_status: pending`. No Unit approval is required. The active Tenant is notified to approve or reject. A Gate Pass is not issued until Tenant approval.

### Verify Gate Pass

`POST /security/verify/`

```json
{"code": "ENT-20261214-ABC123"}
```

`code` is the Gate Pass code or the value encoded in the QR code. The response includes `is_valid_for_entry` and `verification_status`.

### Check-in

`POST /security/check-in/`

```json
{
  "gate_pass_code": "ENT-20261214-ABC123",
  "id_type": "national_id",
  "id_number": "ID1234567890",
  "notes": "ID verified"
}
```

Use either `gate_pass_code` (or `code`) or `visit_id` to identify the visit. `id_type` must be one of `national_id`, `passport`, `driving_license`, or `other`. `id_type` and `id_number` are optional, but if one is supplied both must be supplied. Valid `id_type` values are `national_id`, `passport`, `driving_license`, and `other`. Only approved visits can be checked in. Exactly one Security ID Tag is assigned; if no tag can be allocated, check-in fails without recording the entry.

### Return original ID card

`POST /security/return-id-card/`

Send either:
```json
{"gate_pass_code": "ENT-20261214-ABC123"}
```
or:
```json
{"visit_id": 45}
```

### Return Security ID Tag

`POST /security/return-id-tag/`

Send either:
```json
{"tag_number": "TAG-101"}
```
or:
```json
{"issue_id": 18}
```

Only an active issued tag can be returned. The same issue cannot be returned twice.

### Check-out

`POST /security/check-out/`

```json
{
  "gate_pass_code": "ENT-20261214-ABC123",
  "return_id": true,
  "notes": "Visitor departed"
}
```

Use `gate_pass_code` (or `code`) or `visit_id`. Check-out requires a recorded check-in. All issued ID Tags must first be returned. If an original ID card was recorded as received, it must also be returned before checkout. The `return_id` field defaults to `false`; set it to `true` only when the guest's original ID is physically being handed back during this checkout. Alternatively, call `/security/return-id-card/` first and then check out.

## 5. Important integration notes

1. Login first, then store and send the JWT access token as `Authorization: Bearer <token>`.
2. Handle `401` by refreshing the token; if refresh fails, send the user back to login.
3. Handle `403` as an authorization/workflow restriction, not as a retryable network error.
4. Use IDs returned by the API; do not hardcode Tenant, Unit, Purpose, or Gate Pass IDs.
5. Send `multipart/form-data` when uploading `guest_photo`; otherwise use JSON.
6. Dates use `YYYY-MM-DD`; times use `HH:MM:SS`.
7. Never expose full ID document numbers in Gate Pass screens or logs; the API returns masked values in Gate Pass data.
8. All Security list/detail actions are restricted to the Security user's assigned Building. Tenant data is restricted to the authenticated Tenant's own profile and allocations.

## 6. Deployment verification

The OpenAPI `servers` URL is generated from the request host. Verify the exact public API base URL and TLS/reverse-proxy configuration on the deployed server before configuring the mobile apps. A successful schema response confirms that the documentation endpoint is reachable; each login and business endpoint still needs to be tested against the deployed database and credentials.


## Resident authentication architecture

There is one resident role: **Tenant**. Both Owner and Rental accounts authenticate through `POST /tenant/auth/login/` and use the same `/tenant/` APIs. The authenticated profile returns `tenant_type` (`owner` or `rental`) as a Tenant attribute. `Unit` remains the physical apartment/flat and is never an API role or login identity. Tenant data access is scoped to the authenticated Tenant and its active allocations.

No Householder login, authentication, permission, serializer, view, or `/householder/` API namespace is provided. Security remains a separate BuildingStaff role with Building-scoped access.


## 7. Extended Tenant endpoints

All endpoints below require a Tenant JWT and return only records belonging to the authenticated Tenant.

| Method | URL | Purpose |
|---|---|---|
| GET | `/tenant/family-members/` | List Tenant family members |
| GET | `/tenant/staff-members/` | List active Tenant staff members |
| GET | `/tenant/guest-visits/upcoming/` | Upcoming visits for the authenticated Tenant |
| POST | `/tenant/auth/change-password/` | Change Tenant password; requires old_password, new_password and confirm_password |

## 8. Extended Security endpoints

All endpoints below require a Security JWT and `IsBuildingSecurity`. All resources are scoped to the authenticated Security account's assigned Building.

| Method | URL | Purpose |
|---|---|---|
| GET | `/security/dashboard/` | Today's visitors, pending approvals, active/check-out counts, available ID inventory and held documents |
| GET | `/security/building/` | Assigned Building details |
| GET | `/security/tenants/` | Active Tenants and their active Units; supports `?search=` |
| GET | `/security/tenants/{pk}/` | Tenant detail and active Units |
| GET | `/security/units/` | Active Units; supports `?search=` |
| GET | `/security/units/{pk}/` | Unit detail |
| POST | `/security/guest-visits/walk-in/` | Register walk-in for Tenant approval |
| GET | `/security/gate-passes/{code}/` | Gate Pass lookup and verification |
| POST | `/security/verify/` | Verify QR/Gate Pass code using `{"code":"ENT-..."}` |
| POST | `/security/check-in/` | Check in approved visitor; existing workflow allocates one ID Tag |
| POST | `/security/check-out/` | Check out after required ID/tag returns |
| GET | `/security/visitors/active/` | Active visitors |
| GET | `/security/visitors/history/` | Visitor history; supports `?search=`, `?status=`, `?date_from=`, `?date_to=`, `?tenant_id=`, `?unit_id=` |
| GET | `/security/guest-visits/` | Alias for Building-scoped visit history with the same filters |
| GET | `/security/guest-visits/{pk}/` | Visit detail in assigned Building |
| GET | `/security/visitors/{pk}/` | Visitor detail |
| GET | `/security/id-cards/` | Dynamic ID card inventory (existing `IDTag` records with `tag_type=dynamic`) |
| GET | `/security/id-tags/` | ID Tag inventory; supports `?status=` |
| GET | `/security/id-tags/history/` | ID Tag issue/return history |
| POST | `/security/return-id-card/` | Return visitor's original identity document recorded at check-in |
| POST | `/security/return-id-tag/` | Return issued ID Tag |
| GET | `/security/hold-documents/` | List Hold Documents; supports `?status=` and `?search=` |
| POST | `/security/hold-documents/` | Create Hold Document; `visit_id` is required to enforce Building ownership |
| GET | `/security/hold-documents/{pk}/` | Hold Document detail |
| POST | `/security/hold-documents/{pk}/collect/` | Mark held item/document as collected; cannot collect twice |

### Hold Document create example

```json
{
  "visit_id": 45,
  "person_type": "guest",
  "person_name": "Alex Thomas",
  "person_mobile": "9876543210",
  "item_name": "Passport",
  "description": "Original passport retained at reception",
  "quantity": 1,
  "reference_number": "HD-2026-001",
  "notes": "Return on visitor checkout"
}
```

`person_type` must be one of `guest`, `tenant`, `staff`, or `other`; `quantity` must be a positive integer. The API requires a related `visit_id` because the existing HoldDocument model has no Building foreign key. This ensures a Security user cannot create or read an unscoped document for another Building.

### Existing data model limitation: ID Cards

The inspected project does not contain a separate ID Card inventory model. Visitor original identity documents are tracked on `GuestVisit` (`id_received_at`, `id_returned_at`, and related fields). Dynamic/predefined physical tags are tracked by `IDTag` and `IDTagIssue`. Accordingly, `/security/id-cards/` reports existing dynamic `IDTag` records; it does not introduce a new table or pretend that a separate card model exists. Card/tag issuance for a visitor continues through the existing check-in workflow, and tag returns use `/security/return-id-tag/`.

### Company Admin / Security account management

The existing browser Security account creation/edit workflow is restricted to `request.user.is_superuser` (Super Admin), not Company Admin. No Company Admin permission is added to Security account management, because that would broaden the existing privilege model. Security authentication remains a separate `BuildingStaff` account. The existing web account management remains unchanged.

## 9. Implementation status and limitations

The API implementation reuses the existing Django models and does not add or alter database models. There is no logout/revocation endpoint in the current JWT configuration; access tokens expire and refresh is provided by `/auth/token/refresh/`. No new password-change API is exposed because the inspected API did not previously define a secure password-change workflow. Runtime verification must be performed in the project's supported Python/Django environment before deployment.
