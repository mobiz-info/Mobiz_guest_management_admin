from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from api.views import (
    # Master viewsets
    CountryViewSet,
    StateViewSet,
    DistrictViewSet,
    AreaViewSet,
    DesignationViewSet,
    EstablishmentTypeViewSet,
    PurposeOfVisitViewSet,

    # Auth
    UnifiedLoginAPIView,
    TenantLoginAPIView,
    SecurityLoginAPIView,
    SecurityMeAPIView,
    MeAPIView,
    TenantMeAPIView,


    # Tenant Application
    TenantProfileUpdateAPIView,
    TenantUnitsAPIView,
    TenantDashboardAPIView,
    TenantAdvanceVisitCreateAPIView,
    TenantWalkInVisitCreateAPIView,
    TenantVisitListAPIView,
    TenantPendingApprovalsAPIView,
    TenantApproveVisitAPIView,
    TenantRejectVisitAPIView,
    TenantGatePassListAPIView,
    TenantGatePassDetailAPIView,
    TenantVisitHistoryAPIView,
    TenantActiveVisitorsAPIView,
    TenantVisitDetailAPIView,

    # Security Services
    SecurityTenantListAPIView,
    SecurityWalkInVisitCreateAPIView,
    SecurityVerifyGatePassAPIView,
    SecurityCheckInAPIView,
    SecurityCheckOutAPIView,
    SecurityReturnIdCardAPIView,
    SecurityReturnIdTagAPIView,
    SecurityActiveVisitorsAPIView,
    SecurityVisitorHistoryAPIView,
    SecurityDashboardAPIView,
    SecurityBuildingAPIView,
    SecurityUnitListAPIView,
    SecurityUnitDetailAPIView,
    SecurityTenantDetailAPIView,
    SecurityVisitorDetailAPIView,
    SecurityIDTagInventoryAPIView,
    SecurityIDTagHistoryAPIView,
    SecurityIDCardInventoryAPIView,
    SecurityHoldDocumentListCreateAPIView,
    SecurityHoldDocumentDetailAPIView,
    SecurityHoldDocumentCollectAPIView,
    TenantFamilyMembersAPIView,
    TenantStaffMembersAPIView,
    TenantUpcomingVisitsAPIView,
    TenantChangePasswordAPIView,
    SecurityStaffMembersAPIView,

    # Notifications
    TenantNotificationListAPIView,
    TenantNotificationUnreadCountAPIView,
    TenantNotificationMarkReadAPIView,
    TenantNotificationMarkAllReadAPIView,
    SecurityNotificationListAPIView,
    SecurityNotificationUnreadCountAPIView,
    SecurityNotificationMarkReadAPIView,
    SecurityNotificationMarkAllReadAPIView,

    # Docs & Schema
    OpenAPISchemaAPIView,
    SwaggerUIView,
)

router = DefaultRouter()
router.register(r'countries', CountryViewSet, basename='country')
router.register(r'states', StateViewSet, basename='state')
router.register(r'districts', DistrictViewSet, basename='district')
router.register(r'areas', AreaViewSet, basename='area')
router.register(r'designations', DesignationViewSet, basename='designation')
router.register(r'establishment-types', EstablishmentTypeViewSet, basename='establishment-type')
router.register(r'purposes-of-visit', PurposeOfVisitViewSet, basename='purpose-of-visit')

urlpatterns = [
    # OpenAPI & Swagger UI Documentation
    path('schema/', OpenAPISchemaAPIView.as_view(), name='api_schema'),
    path('docs/', SwaggerUIView.as_view(), name='api_docs'),

    # Authentication & JWT
    path('auth/login/', UnifiedLoginAPIView.as_view(), name='api_login'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='api_token_refresh'),
    path('auth/me/', MeAPIView.as_view(), name='api_me'),

    # Tenant Mobile Application APIs
    path('tenant/auth/login/', TenantLoginAPIView.as_view(), name='api_tenant_login'),
    path('security/auth/login/', SecurityLoginAPIView.as_view(), name='api_security_login'),
    path('security/auth/me/', SecurityMeAPIView.as_view(), name='api_security_me'),
    path('security/tenants/', SecurityTenantListAPIView.as_view(), name='api_security_tenants'),
    path('security/guest-visits/walk-in/', SecurityWalkInVisitCreateAPIView.as_view(), name='api_security_walk_in_create'),
    path('security/guest-visits/', SecurityVisitorHistoryAPIView.as_view(), name='api_security_guest_visits'),
    path('security/guest-visits/<int:pk>/', SecurityVisitorDetailAPIView.as_view(), name='api_security_guest_visit_detail'),
    path('tenant/auth/me/', TenantMeAPIView.as_view(), name='api_tenant_me'),
    path('tenant/profile/', TenantProfileUpdateAPIView.as_view(), name='api_tenant_profile'),
    path('tenant/units/', TenantUnitsAPIView.as_view(), name='api_tenant_units'),
    path('tenant/family-members/', TenantFamilyMembersAPIView.as_view(), name='api_tenant_family_members'),
    path('tenant/staff-members/', TenantStaffMembersAPIView.as_view(), name='api_tenant_staff_members'),
    path('tenant/guest-visits/upcoming/', TenantUpcomingVisitsAPIView.as_view(), name='api_tenant_upcoming_visits'),
    path('tenant/auth/change-password/', TenantChangePasswordAPIView.as_view(), name='api_tenant_change_password'),
    path('tenant/dashboard/', TenantDashboardAPIView.as_view(), name='api_tenant_dashboard'),
    path('tenant/guest-visits/advance/', TenantAdvanceVisitCreateAPIView.as_view(), name='api_tenant_advance_visit_create'),
    path('tenant/guest-visits/walk-in/', TenantWalkInVisitCreateAPIView.as_view(), name='api_tenant_walk_in_visit_create'),
    path('tenant/guest-visits/', TenantVisitListAPIView.as_view(), name='api_tenant_visit_list'),
    path('tenant/guest-visits/pending-approvals/', TenantPendingApprovalsAPIView.as_view(), name='api_tenant_pending_approvals'),
    path('tenant/guest-visits/<int:pk>/approve/', TenantApproveVisitAPIView.as_view(), name='api_tenant_visit_approve'),
    path('tenant/guest-visits/<int:pk>/reject/', TenantRejectVisitAPIView.as_view(), name='api_tenant_visit_reject'),
    path('tenant/guest-visits/<int:pk>/', TenantVisitDetailAPIView.as_view(), name='api_tenant_visit_detail'),
    path('tenant/guest-visits/history/', TenantVisitHistoryAPIView.as_view(), name='api_tenant_visit_history'),
    path('tenant/gate-passes/', TenantGatePassListAPIView.as_view(), name='api_tenant_gate_passes'),
    path('tenant/gate-passes/<int:pk>/', TenantGatePassDetailAPIView.as_view(), name='api_tenant_gate_pass_detail'),
    path('tenant/gate-passes/by-code/<str:code>/', TenantGatePassDetailAPIView.as_view(), name='api_tenant_gate_pass_by_code'),
    path('tenant/visitors/active/', TenantActiveVisitorsAPIView.as_view(), name='api_tenant_active_visitors'),
    path('tenant/notifications/', TenantNotificationListAPIView.as_view(), name='api_tenant_notifications'),
    path('tenant/notifications/unread-count/', TenantNotificationUnreadCountAPIView.as_view(), name='api_tenant_notifications_unread_count'),
    path('tenant/notifications/<int:pk>/read/', TenantNotificationMarkReadAPIView.as_view(), name='api_tenant_notification_mark_read'),
    path('tenant/notifications/mark-all-read/', TenantNotificationMarkAllReadAPIView.as_view(), name='api_tenant_notifications_mark_all_read'),

    # Security Services (BuildingStaff account)
    path('security/dashboard/', SecurityDashboardAPIView.as_view(), name='api_security_dashboard'),
    path('security/building/', SecurityBuildingAPIView.as_view(), name='api_security_building'),
    path('security/units/', SecurityUnitListAPIView.as_view(), name='api_security_units'),
    path('security/units/<int:pk>/', SecurityUnitDetailAPIView.as_view(), name='api_security_unit_detail'),
    path('security/tenants/<int:pk>/', SecurityTenantDetailAPIView.as_view(), name='api_security_tenant_detail'),
    path('security/visitors/<int:pk>/', SecurityVisitorDetailAPIView.as_view(), name='api_security_visitor_detail'),
    path('security/gate-passes/<str:code>/', SecurityVerifyGatePassAPIView.as_view(), name='api_security_gate_pass_detail'),
    path('security/id-cards/', SecurityIDCardInventoryAPIView.as_view(), name='api_security_id_cards'),
    path('security/id-tags/', SecurityIDTagInventoryAPIView.as_view(), name='api_security_id_tags'),
    path('security/id-tags/history/', SecurityIDTagHistoryAPIView.as_view(), name='api_security_id_tag_history'),
    path('security/hold-documents/', SecurityHoldDocumentListCreateAPIView.as_view(), name='api_security_hold_documents'),
    path('security/hold-documents/<int:pk>/', SecurityHoldDocumentDetailAPIView.as_view(), name='api_security_hold_document_detail'),
    path('security/hold-documents/<int:pk>/collect/', SecurityHoldDocumentCollectAPIView.as_view(), name='api_security_hold_document_collect'),
    path('security/verify/', SecurityVerifyGatePassAPIView.as_view(), name='api_security_verify'),
    path('security/check-in/', SecurityCheckInAPIView.as_view(), name='api_security_check_in'),
    path('security/check-out/', SecurityCheckOutAPIView.as_view(), name='api_security_check_out'),
    path('security/return-id-card/', SecurityReturnIdCardAPIView.as_view(), name='api_security_return_id_card'),
    path('security/return-id-tag/', SecurityReturnIdTagAPIView.as_view(), name='api_security_return_id_tag'),
    path('security/visitors/active/', SecurityActiveVisitorsAPIView.as_view(), name='api_security_active_visitors'),
    path('security/visitors/history/', SecurityVisitorHistoryAPIView.as_view(), name='api_security_visitor_history'),
    path('security/notifications/', SecurityNotificationListAPIView.as_view(), name='api_security_notifications'),
    path('security/notifications/unread-count/', SecurityNotificationUnreadCountAPIView.as_view(), name='api_security_notifications_unread_count'),
    path('security/notifications/<int:pk>/read/', SecurityNotificationMarkReadAPIView.as_view(), name='api_security_notification_mark_read'),
    path('security/notifications/mark-all-read/', SecurityNotificationMarkAllReadAPIView.as_view(), name='api_security_notifications_mark_all_read'),
    path(
    'security/staff-members/',
    SecurityStaffMembersAPIView.as_view(),
    name='api_security_staff_members'
    ),
    # Master routes
    path('', include(router.urls)),
]
