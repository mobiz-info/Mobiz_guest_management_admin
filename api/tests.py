from datetime import date, timedelta
from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from core.models import (
    Country,
    State,
    District,
    Area,
    Designation,
    EstablishmentType,
    PurposeOfVisit,
)
from operations.models import (
    Company,
    BuildingStaff,
    WorkSite,
    Building,
    Floor,
    Unit,
    Tenant,
    TenantUnitAllocation,
    GuestVisit,
    GuestVisitAccompanyingPerson,
    Notification,
    IDTag,
    IDTagIssue,
)


class MobizAPIBaseTestCase(APITestCase):
    def setUp(self):
        # 1. Master Records
        self.country, _ = Country.objects.get_or_create(name="India", defaults={'currency_code': 'INR', 'dial_code': '+91', 'status': True})
        self.state, _ = State.objects.get_or_create(country=self.country, name="Kerala", defaults={'status': True})
        self.district, _ = District.objects.get_or_create(state=self.state, name="Kozhikode", defaults={'status': True})
        self.area, _ = Area.objects.get_or_create(district=self.district, name="City Center", defaults={'status': True})
        self.est_type, _ = EstablishmentType.objects.get_or_create(name="Residential", defaults={'status': True})
        self.purpose1, _ = PurposeOfVisit.objects.get_or_create(name="Family Visit", defaults={'status': True})
        self.purpose2, _ = PurposeOfVisit.objects.get_or_create(name="Maintenance", defaults={'status': True})

        # 2. Company & Site
        self.company = Company.objects.create(
            name="Alpha Properties",
            address="123 Alpha Way",
            country=self.country,
            state=self.state,
            district=self.district,
            area=self.area,
            status=True,
        )
        self.work_site = WorkSite.objects.create(
            company=self.company,
            name="Alpha Site",
            address="Site Address 1",
            location="Downtown",
            status=True,
        )
        self.building = Building.objects.create(
            company=self.company,
            work_site=self.work_site,
            name="Alpha Tower",
            building_type="apartment",
            address="Building Address 1",
            location="Downtown",
            number_of_floors=5,
            number_of_flats=10,
            status=True,
        )
        self.floor1 = Floor.objects.create(
            building=self.building,
            name="Floor 1",
            floor_number=1,
            status=True,
        )

        # 3. Unit 1 & Tenant 1
        self.u1_user = User.objects.create_user(username="unit101", password="Password123!", email="unit101@alpha.com")
        self.unit1 = Unit.objects.create(
            company=self.company,
            work_site=self.work_site,
            building=self.building,
            floor=self.floor1,
            establishment_type=self.est_type,
            name="101",
            email="unit101@alpha.com",
            mobile_number="9876543210",
            user=self.u1_user,
            unit_type="flat",
            status=True,
        )

        # 4. Unit 2 & Tenant 2 (for isolation testing)
        self.u2_user = User.objects.create_user(username="unit102", password="Password123!", email="unit102@alpha.com")
        self.unit2 = Unit.objects.create(
            company=self.company,
            work_site=self.work_site,
            building=self.building,
            floor=self.floor1,
            establishment_type=self.est_type,
            name="102",
            email="unit102@alpha.com",
            mobile_number="9876543211",
            user=self.u2_user,
            unit_type="flat",
            status=True,
        )

        # 5. Tenant 1 allocated to Unit 1
        self.t1_user = User.objects.create_user(username="tenant_john", password="Password123!", email="john@example.com")
        self.tenant1 = Tenant.objects.create(
            unit=self.unit1,
            user=self.t1_user,
            full_name="John Doe",
            mobile_number="9876500001",
            email="john@example.com",
            tenant_type="rental",
            status=True,
        )
        TenantUnitAllocation.objects.create(tenant=self.tenant1, unit=self.unit1)

        # 6. Tenant 2 allocated to Unit 2
        self.t2_user = User.objects.create_user(username="tenant_alice", password="Password123!", email="alice@example.com")
        self.tenant2 = Tenant.objects.create(
            unit=self.unit2,
            user=self.t2_user,
            full_name="Alice Smith",
            mobile_number="9876500002",
            email="alice@example.com",
            tenant_type="owner",
            status=True,
        )
        TenantUnitAllocation.objects.create(tenant=self.tenant2, unit=self.unit2)

        # 7. Pre-created ID Tag for Security
        self.id_tag1 = IDTag.objects.create(
            tag_number="TAG-101",
            building=self.building,
            tag_type=IDTag.TYPE_PREDEFINED,
            status=IDTag.STATUS_AVAILABLE,
        )

    def login_as_tenant(self):
        resp = self.client.post('/api/tenant/auth/login/', {'username': 'tenant_john', 'password': 'Password123!'})
        token = resp.data['data']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        return resp

    def create_security_account(self):
        user = User.objects.create_user(
            username="security_alpha", password="Password123!", email="security@alpha.com"
        )
        BuildingStaff.objects.create(
            building=self.building, user=user, staff_name="Alpha Security",
            designation="Security Officer", mobile="9876501234",
            email="security@alpha.com", status=True,
        )
        return user

    def login_as_security(self):
        if not User.objects.filter(username="security_alpha").exists():
            self.create_security_account()
        resp = self.client.post(
            '/api/security/auth/login/',
            {'username': 'security_alpha', 'password': 'Password123!'},
        )
        token = resp.data['data']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        return resp


class MobizAPITests(MobizAPIBaseTestCase):

    # ---------------------------------------------------------
    # 1. AUTHENTICATION & LOGIN TESTS
    # ---------------------------------------------------------

    def test_unit_account_has_no_resident_api_role_or_login(self):
        tenant_login = self.client.post(
            '/api/tenant/auth/login/',
            {'username': 'unit101', 'password': 'Password123!'},
        )
        self.assertEqual(tenant_login.status_code, status.HTTP_403_FORBIDDEN)
        unified_login = self.client.post(
            '/api/auth/login/',
            {'username': 'unit101', 'password': 'Password123!'},
        )
        self.assertEqual(unified_login.status_code, status.HTTP_403_FORBIDDEN)
        for path in (
            '/api/householder/auth/login/',
            '/api/householder/auth/me/',
            '/api/householder/unit/',
            '/api/householder/dashboard/',
            '/api/householder/guest-visits/advance/',
            '/api/householder/',
        ):
            response = self.client.get(path)
            self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND, path)

    def test_owner_and_rental_share_tenant_login(self):
        owner = self.client.post(
            '/api/tenant/auth/login/',
            {'username': 'tenant_alice', 'password': 'Password123!'},
        )
        self.assertEqual(owner.status_code, status.HTTP_200_OK)
        self.assertEqual(owner.data['data']['user']['role'], 'tenant')
        self.assertEqual(owner.data['data']['user']['tenant']['tenant_type'], 'owner')

    def test_tenant_login_success(self):
        resp = self.client.post('/api/tenant/auth/login/', {'username': 'tenant_john', 'password': 'Password123!'})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data['success'])
        self.assertIn('access', resp.data['data'])
        self.assertEqual(resp.data['data']['user']['role'], 'tenant')
        self.assertEqual(resp.data['data']['user']['tenant']['full_name'], 'John Doe')
        self.assertEqual(resp.data['data']['user']['tenant']['tenant_type'], 'rental')

    def test_unified_login(self):
        resp = self.client.post('/api/auth/login/', {'username': 'tenant_john', 'password': 'Password123!'})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data['success'])
        self.assertEqual(resp.data['data']['user']['role'], 'tenant')

    def test_login_invalid_password(self):
        resp = self.client.post('/api/tenant/auth/login/', {'username': 'tenant_john', 'password': 'WrongPassword'})
        self.assertEqual(resp.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(resp.data['success'])



    def test_security_login_and_profile(self):
        security_user = User.objects.create_user(
            username="security_alpha", password="Password123!",
            email="security@alpha.com",
        )
        BuildingStaff.objects.create(
            building=self.building, user=security_user,
            staff_name="Alpha Security", designation="Security Officer",
            mobile="9876501234", email="security@alpha.com", status=True,
        )
        resp = self.client.post(
            '/api/security/auth/login/',
            {'username': 'security_alpha', 'password': 'Password123!'},
        )
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertTrue(resp.data['success'])
        self.assertEqual(resp.data['data']['user']['role'], 'security')
        self.assertEqual(resp.data['data']['user']['security']['building_id'], self.building.id)

        token = resp.data['data']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        profile = self.client.get('/api/security/auth/me/')
        self.assertEqual(profile.status_code, status.HTTP_200_OK)
        self.assertEqual(profile.data['data']['building_name'], self.building.name)

    def test_tenant_cannot_use_security_endpoints(self):
        self.login_as_tenant()
        response = self.client.get('/api/security/visitors/active/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_tenant_and_security_notification_routes_are_role_scoped(self):
        self.login_as_tenant()
        tenant_to_security = self.client.get('/api/security/notifications/')
        self.assertEqual(tenant_to_security.status_code, status.HTTP_403_FORBIDDEN)

        self.login_as_security()
        security_to_tenant = self.client.get('/api/tenant/notifications/')
        self.assertEqual(security_to_tenant.status_code, status.HTTP_403_FORBIDDEN)

    def test_security_login_rejects_non_security_user(self):
        resp = self.client.post(
            '/api/security/auth/login/',
            {'username': 'tenant_john', 'password': 'Password123!'},
        )
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(resp.data['success'])

    # ---------------------------------------------------------
    # 3. TENANT PROFILE, UNITS & DASHBOARD
    # ---------------------------------------------------------

    def test_tenant_profile_and_units_and_dashboard(self):
        self.login_as_tenant()
        resp_me = self.client.get('/api/tenant/auth/me/')
        self.assertEqual(resp_me.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_me.data['data']['full_name'], 'John Doe')
        self.assertEqual(len(resp_me.data['data']['allocated_units']), 1)

        resp_units = self.client.get('/api/tenant/units/')
        self.assertEqual(resp_units.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resp_units.data['data']), 1)
        self.assertEqual(resp_units.data['data'][0]['name'], '101')

        resp_dash = self.client.get('/api/tenant/dashboard/')
        self.assertEqual(resp_dash.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_dash.data['data']['tenant_name'], 'John Doe')
        self.assertEqual(resp_dash.data['data']['allocated_units_count'], 1)

    def test_tenant_profile_update(self):
        self.login_as_tenant()
        resp = self.client.patch('/api/tenant/profile/', {'address': 'Penthouse Suite 101', 'notes': 'VIP Tenant'})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data['data']['address'], 'Penthouse Suite 101')
        self.tenant1.refresh_from_db()
        self.assertEqual(self.tenant1.address, 'Penthouse Suite 101')

    # ---------------------------------------------------------
    # 4. WORKFLOW A: TENANT ADVANCE GUEST VISIT
    # (Auto-generates Gate Pass and QR code)
    # ---------------------------------------------------------

    def test_workflow_a_tenant_advance_visit_auto_approval_and_gate_pass(self):
        self.login_as_tenant()
        payload = {
            'unit': self.unit1.id,
            'guest_name': 'Robert Brown',
            'guest_mobile_number': '9876500099',
            'purpose_of_visit': str(self.purpose1.id),
            'visit_date': str(date.today()),
            'visit_time': '14:30:00',
            'additional_visitors': 2,
            'accompanying_people': [
                {'name': 'Sarah Brown', 'mobile_number': '9876500098'},
                {'name': 'Tommy Brown', 'mobile_number': '9876500097'},
            ],
            'vehicle_details': 'KL-11-AB-1234',
            'notes': 'Family dinner',
        }
        resp = self.client.post('/api/tenant/guest-visits/advance/', payload, format='json')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertTrue(resp.data['success'])
        gate_pass_data = resp.data['data']
        self.assertEqual(gate_pass_data['status'], 'approved')
        self.assertTrue(gate_pass_data['gate_pass_code'].startswith('ENT-'))
        self.assertTrue(gate_pass_data['qr_code_image'].startswith('data:image/png;base64,'))
        self.assertEqual(len(gate_pass_data['accompanying_people']), 2)

        

    # ---------------------------------------------------------
    # 6. WORKFLOW C: SECURITY-REGISTERED WALK-IN
    # (Security registers -> Tenant approves/rejects -> Gate Pass generated)
    # ---------------------------------------------------------

    def test_workflow_c_security_walk_in_tenant_approval_lifecycle(self):
        self.login_as_security()
        payload = {
            'tenant': self.tenant1.id, 'unit': self.unit1.id,
            'guest_name': 'Courier Delivery', 'guest_mobile_number': '9876511111',
            'purpose_of_visit': str(self.purpose1.id), 'visit_date': str(date.today()),
            'notes': 'Parcel delivery at door',
        }
        create_resp = self.client.post('/api/security/guest-visits/walk-in/', payload, format='json')
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        visit_id = create_resp.data['data']['id']
        self.assertEqual(create_resp.data['data']['status'], 'pending')
        self.assertEqual(create_resp.data['data']['unit_approval_status'], 'approved')
        self.assertEqual(create_resp.data['data']['tenant_approval_status'], 'pending')

        self.login_as_tenant()
        pending = self.client.get('/api/tenant/guest-visits/pending-approvals/')
        self.assertEqual(pending.status_code, status.HTTP_200_OK)
        self.assertIn(visit_id, [item['id'] for item in pending.data['data']])
        approve = self.client.post(f'/api/tenant/guest-visits/{visit_id}/approve/')
        self.assertEqual(approve.status_code, status.HTTP_200_OK)
        self.assertEqual(approve.data['data']['status'], 'approved')
        self.assertTrue(approve.data['data']['gate_pass_code'].startswith('ENT-'))

    def test_tenant_cannot_create_walk_in_and_can_reject_security_request(self):
        self.login_as_tenant()
        forbidden = self.client.post('/api/tenant/guest-visits/walk-in/', {}, format='json')
        self.assertEqual(forbidden.status_code, status.HTTP_403_FORBIDDEN)

        self.login_as_security()
        payload = {
            'tenant': self.tenant1.id, 'unit': self.unit1.id,
            'guest_name': 'Uninvited Visitor', 'guest_mobile_number': '9876522222',
            'purpose_of_visit': str(self.purpose1.id), 'visit_date': str(date.today()),
        }
        created = self.client.post('/api/security/guest-visits/walk-in/', payload, format='json')
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        visit_id = created.data['data']['id']

        self.login_as_tenant()
        rejected = self.client.post(f'/api/tenant/guest-visits/{visit_id}/reject/')
        self.assertEqual(rejected.status_code, status.HTTP_200_OK)
        self.assertEqual(rejected.data['data']['status'], 'denied')

    # 7. SECURITY SERVICES: VERIFY, CHECK-IN, RETURN, CHECKOUT
    # ---------------------------------------------------------

    def test_security_full_checkin_checkout_workflow(self):
        # Create an approved visit with gate pass
        self.login_as_tenant()
        payload = {
            'unit': self.unit1.id,
            'guest_name': 'Security Test Visitor',
            'guest_mobile_number': '9876533333',
            'purpose_of_visit': str(self.purpose1.id),
            'visit_date': str(date.today()),
        }
        res = self.client.post('/api/tenant/guest-visits/advance/', payload, format='json')
        gp_code = res.data['data']['gate_pass_code']
        visit_id = res.data['data']['id']

        # Authenticate with the dedicated Security account.
        self.login_as_security()

        # 1. Verify Gate Pass
        verify_resp = self.client.post('/api/security/verify/', {'code': gp_code})
        self.assertEqual(verify_resp.status_code, status.HTTP_200_OK)
        self.assertTrue(verify_resp.data['data']['is_valid_for_entry'])
        self.assertEqual(verify_resp.data['data']['verification_status'], 'Valid for Entry')

        # 2. Check-in
        checkin_payload = {
            'gate_pass_code': gp_code,
            'id_type': 'national_id',
            'id_number': 'ID1234567890',
            'notes': 'Identity verified at gate',
        }
        checkin_resp = self.client.post('/api/security/check-in/', checkin_payload)
        self.assertEqual(checkin_resp.status_code, status.HTTP_200_OK)
        self.assertTrue(checkin_resp.data['data']['is_checked_in'])
        assigned_tag = checkin_resp.data['data']['issued_tag_number']
        self.assertTrue(bool(assigned_tag))

        # Check Active Visitors list
        active_resp = self.client.get('/api/security/visitors/active/')
        self.assertEqual(active_resp.status_code, status.HTTP_200_OK)
        active_ids = [v['id'] for v in active_resp.data['data']]
        self.assertIn(visit_id, active_ids)

        # 3. Check-out without returning ID tag must fail!
        checkout_premature = self.client.post('/api/security/check-out/', {'gate_pass_code': gp_code})
        self.assertEqual(checkout_premature.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('outstanding_tags', checkout_premature.data['errors'])

        # 4. Return ID tag
        tag_return_resp = self.client.post('/api/security/return-id-tag/', {'tag_number': assigned_tag})
        self.assertEqual(tag_return_resp.status_code, status.HTTP_200_OK)

        # 5. Check-out succeeds now (with automatic return_id=True or explicit)
        checkout_resp = self.client.post('/api/security/check-out/', {'gate_pass_code': gp_code, 'return_id': True})
        self.assertEqual(checkout_resp.status_code, status.HTTP_200_OK)
        self.assertTrue(checkout_resp.data['data']['is_checked_out'])

        # Verify not active anymore
        active_after = self.client.get('/api/security/visitors/active/')
        active_after_ids = [v['id'] for v in active_after.data['data']]
        self.assertNotIn(visit_id, active_after_ids)

    # ---------------------------------------------------------
    # 8. NOTIFICATIONS APIS
    # ---------------------------------------------------------

    def test_notification_apis(self):
        # Create test notification
        notif = Notification.objects.create(
            recipient=self.t1_user,
            title="System Alert",
            message="Maintenance tonight at 10 PM",
            notification_type=Notification.TYPE_GENERAL,
        )

        self.login_as_tenant()
        # List
        list_resp = self.client.get('/api/tenant/notifications/')
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_resp.data['data']), 1)

        # Unread count
        count_resp = self.client.get('/api/tenant/notifications/unread-count/')
        self.assertEqual(count_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(count_resp.data['data']['unread_count'], 1)

        # Mark as read
        mark_resp = self.client.post(f'/api/tenant/notifications/{notif.id}/read/')
        self.assertEqual(mark_resp.status_code, status.HTTP_200_OK)

        # Unread count should now be 0
        count_after = self.client.get('/api/tenant/notifications/unread-count/')
        self.assertEqual(count_after.data['data']['unread_count'], 0)

    # ---------------------------------------------------------
    # 9. DATA ISOLATION & PERMISSION BOUNDARIES
    # ---------------------------------------------------------

    def test_tenant_cannot_access_other_tenant_data(self):
        # Create a visit belonging to Tenant 2
        visit2 = GuestVisit.objects.create(
            tenant=self.tenant2,
            unit=self.unit2,
            guest_name="Private Guest for Tenant Alice",
            guest_mobile_number="9876543001",
            purpose_of_visit=self.purpose1,
            visit_date=date.today(),
            status=GuestVisit.STATUS_APPROVED,
            gate_pass_code="ENT-TENANT2-PASS",
        )

        # Log in as Tenant 1 (John)
        self.login_as_tenant()

        # Cannot view Tenant 2 visit detail
        resp_detail = self.client.get(f'/api/tenant/guest-visits/{visit2.id}/')
        self.assertEqual(resp_detail.status_code, status.HTTP_404_NOT_FOUND)

        # Cannot book a visit for a unit not allocated to Tenant 1
        resp_book = self.client.post('/api/tenant/guest-visits/advance/', {
            'unit': self.unit2.id,  # Belongs to Tenant 2, not Tenant 1
            'guest_name': 'Hacker Guest',
            'guest_mobile_number': '9876543002',
            'purpose_of_visit': str(self.purpose1.id),
            'visit_date': str(date.today()),
        })
        self.assertEqual(resp_book.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(resp_book.data['success'])

    # ---------------------------------------------------------
    # 10. DOCUMENTATION & SCHEMA
    # ---------------------------------------------------------

    def test_schema_and_docs_endpoints(self):
        schema_resp = self.client.get('/api/schema/')
        self.assertEqual(schema_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(schema_resp.data['openapi'], '3.0.3')
        self.assertIn('/security/guest-visits/walk-in/', schema_resp.data['paths'])
        self.assertIn('/security/tenants/', schema_resp.data['paths'])
        self.assertIn('/tenant/guest-visits/pending-approvals/', schema_resp.data['paths'])
        self.assertIn('requestBody', schema_resp.data['paths']['/security/guest-visits/walk-in/']['post'])
        self.assertIn('SecurityWalkInRequest', schema_resp.data['components']['schemas'])
        self.assertIn('requestBody', schema_resp.data['paths']['/tenant/auth/login/']['post'])
        self.assertIn('requestBody', schema_resp.data['paths']['/security/auth/login/']['post'])
        self.assertFalse(any('/householder/' in path for path in schema_resp.data['paths']))
        self.assertIn('requestBody', schema_resp.data['paths']['/tenant/profile/']['patch'])
        self.assertIn('content', schema_resp.data['paths']['/security/check-in/']['post']['responses']['200'])
        self.assertIn('MobizSuccessResponse', schema_resp.data['components']['schemas'])
        self.assertIn('MobizErrorResponse', schema_resp.data['components']['schemas'])

        docs_resp = self.client.get('/api/docs/')
        self.assertEqual(docs_resp.status_code, status.HTTP_200_OK)
        self.assertIn(b'swagger-ui', docs_resp.content)


    def test_tenant_upcoming_visits_endpoint(self):
        self.login_as_tenant()
        response = self.client.get('/api/tenant/guest-visits/upcoming/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_tenant_password_change_requires_current_password(self):
        self.login_as_tenant()
        bad = self.client.post('/api/tenant/auth/change-password/', {
            'old_password': 'wrong-password', 'new_password': 'NewStrongPass!2026',
            'confirm_password': 'NewStrongPass!2026',
        }, format='json')
        self.assertEqual(bad.status_code, status.HTTP_400_BAD_REQUEST)
        good = self.client.post('/api/tenant/auth/change-password/', {
            'old_password': 'Password123!', 'new_password': 'NewStrongPass!2026',
            'confirm_password': 'NewStrongPass!2026',
        }, format='json')
        self.assertEqual(good.status_code, status.HTTP_200_OK)

    def test_security_dashboard_is_building_scoped(self):
        self.create_security_account()
        self.login_as_security()
        response = self.client.get('/api/security/dashboard/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['data']['building_id'], self.building.id)

    def test_security_building_and_units_are_scoped(self):
        self.create_security_account()
        self.login_as_security()
        building = self.client.get('/api/security/building/')
        units = self.client.get('/api/security/units/')
        unit = self.client.get(f'/api/security/units/{self.unit1.id}/')
        self.assertEqual(building.status_code, status.HTTP_200_OK)
        self.assertEqual(units.status_code, status.HTTP_200_OK)
        self.assertEqual(unit.status_code, status.HTTP_200_OK)

    def test_security_hold_document_create_and_collect(self):
        self.create_security_account()
        self.login_as_security()
        visit = GuestVisit.objects.create(
            tenant=self.tenant1, unit=self.unit1, guest_name='Hold Doc Guest',
            guest_mobile_number='9876501111', purpose_of_visit=self.purpose1,
            visit_date=date.today(), status=GuestVisit.STATUS_APPROVED,
            gate_pass_code='ENT-HOLD-DOC-TEST',
        )
        created = self.client.post('/api/security/hold-documents/', {
            'visit_id': visit.id, 'person_type': 'guest', 'person_name': 'Hold Doc Guest',
            'item_name': 'Passport', 'quantity': 1, 'reference_number': 'REF-001',
        }, format='json')
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)
        doc_id = created.data['data']['id']
        collected = self.client.post(f'/api/security/hold-documents/{doc_id}/collect/')
        self.assertEqual(collected.status_code, status.HTTP_200_OK)
        self.assertEqual(collected.data['data']['status'], 'collected')

    def test_security_cannot_access_another_building_unit(self):
        self.create_security_account()
        self.login_as_security()
        other_company = Company.objects.create(name='Other Company', address='Other', country=self.country, state=self.state, district=self.district, area=self.area, status=True)
        other_site = WorkSite.objects.create(company=other_company, name='Other Site', address='Other', location='Other', status=True)
        other_building = Building.objects.create(company=other_company, work_site=other_site, name='Other Tower', building_type='apartment', address='Other', location='Other', number_of_floors=1, number_of_flats=1, status=True)
        other_floor = Floor.objects.create(building=other_building, name='Floor 1', floor_number=1, status=True)
        other_unit = Unit.objects.create(company=other_company, work_site=other_site, building=other_building, floor=other_floor, establishment_type=self.est_type, name='901', unit_type='flat', status=True)
        response = self.client.get(f'/api/security/units/{other_unit.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class CompanyLocationCascadeAPITests(APITestCase):
    """The company form's dependent dropdowns must return only child records."""

    def setUp(self):
        self.user = User.objects.create_superuser(
            username='location-admin', email='location-admin@example.com', password='StrongTestPass!2026'
        )
        self.client.force_authenticate(user=self.user)
        self.country_in = Country.objects.create(name='Cascade India')
        self.country_us = Country.objects.create(name='Cascade USA')
        self.state_kerala = State.objects.create(country=self.country_in, name='Cascade Kerala')
        self.state_texas = State.objects.create(country=self.country_us, name='Cascade Texas')
        self.district_kozhikode = District.objects.create(state=self.state_kerala, name='Cascade Kozhikode')
        self.district_austin = District.objects.create(state=self.state_texas, name='Cascade Austin')
        self.area_city = Area.objects.create(district=self.district_kozhikode, name='Cascade City Area')
        self.area_central = Area.objects.create(district=self.district_austin, name='Cascade Central Area')

    def test_states_are_filtered_by_selected_country(self):
        response = self.client.get('/api/states/', {'country': self.country_us.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        returned_ids = {row['id'] for row in response.data}
        self.assertEqual(returned_ids, {self.state_texas.pk})

    def test_districts_are_filtered_by_selected_state(self):
        response = self.client.get('/api/districts/', {'state': self.state_kerala.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        returned_ids = {row['id'] for row in response.data}
        self.assertEqual(returned_ids, {self.district_kozhikode.pk})

    def test_areas_are_filtered_by_selected_district(self):
        response = self.client.get('/api/areas/', {'district': self.district_austin.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        returned_ids = {row['id'] for row in response.data}
        self.assertEqual(returned_ids, {self.area_central.pk})
