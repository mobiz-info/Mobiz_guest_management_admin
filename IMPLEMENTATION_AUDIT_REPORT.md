# Tenant & Security API implementation report

## Scope

Updated the existing Django project without changing its data model or browser UI. The implementation extends the existing `api` app and reuses `Tenant`, `TenantUnitAllocation`, `GuestVisit`, `BuildingStaff`, `IDTag`, `IDTagIssue`, `HoldDocument`, `Notification`, and existing workflow helpers.

## Changed files

- `api/views.py` — added Tenant family/staff lists, upcoming visits, Tenant password change, Security dashboard, assigned Building/Unit/Tenant/visitor detail endpoints, ID card/tag inventory and history, Hold Documents list/create/detail/collect, GET Gate Pass lookup, and search/date/status filters.
- `api/urls.py` — registered the new Tenant and Security routes.
- `api/tests.py` — added tests for upcoming visits, Tenant password change, Security dashboard, Building/Unit scope, Hold Document create/collect, and cross-Building Unit denial.
- `API_DOCUMENTATION.md` — documented added routes, parameters, Hold Document request body, and inspected model limitations.
- `API_DOCUMENTATION.pdf` — regenerated from the Markdown guide.

## Tenant API additions

- `GET /api/tenant/family-members/`
- `GET /api/tenant/staff-members/`
- `GET /api/tenant/guest-visits/upcoming/`
- `POST /api/tenant/auth/change-password/`

Existing Owner and Rental users continue to authenticate through the same Tenant login and `IsTenant` permission. The `tenant_type` field remains descriptive and does not create separate API roles.

## Security API additions

- `GET /api/security/dashboard/`
- `GET /api/security/building/`
- `GET /api/security/units/`
- `GET /api/security/units/{pk}/`
- `GET /api/security/tenants/{pk}/`
- `GET /api/security/guest-visits/`
- `GET /api/security/guest-visits/{pk}/`
- `GET /api/security/visitors/{pk}/`
- `GET /api/security/gate-passes/{code}/`
- `GET /api/security/id-cards/`
- `GET /api/security/id-tags/`
- `GET /api/security/id-tags/history/`
- `GET, POST /api/security/hold-documents/`
- `GET /api/security/hold-documents/{pk}/`
- `POST /api/security/hold-documents/{pk}/collect/`

Existing Security login, `/auth/me/`, walk-in registration, QR verification, check-in/check-out, ID returns, active visitor/history and notification endpoints remain in place. New endpoints use `IsBuildingSecurity` and Building-scoped querysets.

## Existing model limitations (not silently papered over)

1. There is no separate ID Card model/table. Original identity documents are represented by `GuestVisit` ID receipt/return fields. Dynamic/predefined inventory and per-visit issue history use `IDTag` and `IDTagIssue`. `/security/id-cards/` therefore exposes existing dynamic-tag inventory only; it does not create a duplicate card model.
2. `HoldDocument` has no Building foreign key. The new mobile create endpoint requires a related `visit_id`, verifies that visit belongs to the authenticated Security user's Building, and scopes reads/collection through that visit. Legacy unlinked HoldDocument rows cannot safely be assigned to a Building from existing data and are not exposed through this scoped API.
3. `GuestVisit` has no explicit Gate Pass expiry timestamp. Existing verification uses approval state, check-in state and Building ownership; no independent expiry policy has been invented.
4. The existing browser Security account create/edit views are restricted to `is_superuser` (Super Admin), not Company Admin. No Company Admin privilege expansion or account-management endpoint was added. Existing browser account management is unchanged.
5. The JWT configuration has refresh but no token blacklist/logout route. Tenant password change was added; a Security password-change workflow was not present in the inspected Security web flow.

## Householder audit

No active Householder route, view, serializer, permission or authentication implementation was found in `api/views.py`, `api/serializers.py`, `api/permissions.py`, `api/urls.py`, `operations/views.py`, or `operations/models.py`. Remaining mentions are documentation/test assertions about removal. Historical migration references were not changed.

## Preservation verification

Compared the updated working tree with the uploaded source ZIP:

- `db.sqlite3`: byte-for-byte unchanged.
- `.git/`: all archived Git files byte-for-byte unchanged.
- `templates/`: unchanged.
- `static/`: unchanged.
- `core/migrations/`, `operations/migrations/`, `reports/migrations/`, `api/migrations/`: unchanged.
- SQLite `PRAGMA integrity_check`: `ok`.
- No models or migrations were added or changed.

The archive's existing Git working tree was already reported dirty against its included index before these API edits; only the five implementation and documentation files listed above (plus this audit report) differ from the source ZIP as a result of this work. No commit, push, branch switch, reset, clean, or remote change was performed.

## Static checks and runtime test status

- Python source compilation: passed for all project `.py` files (syntax compilation only; does not import Django).
- `python manage.py check`: not run successfully — environment lacks Django (`ModuleNotFoundError: No module named 'django'`).
- `python manage.py makemigrations --check --dry-run`: blocked by missing Django.
- `python manage.py showmigrations`: blocked by missing Django.
- `python manage.py test api`: blocked by missing Django.
- `python manage.py test operations`: blocked by missing Django.
- `python manage.py test`: blocked by missing Django.

Installing the pinned requirements was attempted, but package index/network access was unavailable. No runtime test is claimed as passed. Run the six commands above in the project's supported Python 3.11 environment before deployment.

## Readiness

This is an implementation update with additional automated tests and static checks, not a production-readiness certification. Runtime verification remains mandatory, especially for database-specific row-locking behavior and end-to-end mobile flows.
