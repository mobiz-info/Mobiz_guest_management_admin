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
| GET | `/tenant/guest-visits/` | List own guest visits |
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
  "purpose_of_visit": "PURPOSE_UUID",
  "visit_date": "2026-12-20"
}
```

Optional fields: `visit_time`, `vehicle_details`, `additional_visitors`, `accompanying_people` (array of `{ "name": "...", "mobile_number": "..." }`), `notes`, and `guest_photo` (file).

The `unit` must be actively allocated to the logged-in Tenant. Advance bookings created by the Tenant are auto-approved and a Gate Pass / QR data is returned immediately.

### Walk-in approval

Walk-ins are registered by Building Security, not by Tenant. Tenant app should call `GET /tenant/guest-visits/pending-approvals/` to display requests (including Security-registered walk-ins and any legacy Householder-originated pending advance requests). Approve with `POST /tenant/guest-visits/{id}/approve/` or reject with `POST /tenant/guest-visits/{id}/reject/`. Approval creates the Gate Pass and QR data. A Tenant cannot approve another Tenant's visit or process an advance booking through these approval endpoints.

The legacy `POST /tenant/guest-visits/walk-in/` route is retained for compatibility but now returns `403 Forbidden`; do not use it in the Tenant app.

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
  "purpose_of_visit": "PURPOSE_UUID",
  "visit_date": "2026-12-14"
}
```

Optional fields: `visit_time`, `vehicle_details`, `additional_visitors`, `accompanying_people`, `notes`, and `guest_photo`.

The selected Tenant must have an active allocation to the selected Unit, and the Unit must belong to the Security user's assigned Building. The request is created as `pending`, with `unit_approval_status: approved` and `tenant_approval_status: pending`. The Tenant is notified to approve or reject. A Gate Pass is not issued until Tenant approval.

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
