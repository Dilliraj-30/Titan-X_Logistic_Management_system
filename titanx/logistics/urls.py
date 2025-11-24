from django.urls import path
from . import views

urlpatterns = [
    # Public URLs
    path('', views.home, name='home'),
    path('services/', views.services, name='services'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('report/',views.report,name='report'),
    
    # Authentication URLs
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('register/', views.register, name='register'),
    
    # Customer URLs
    path('new-shipment/', views.new_shipment, name='new_shipment'),
    path('track/', views.track_shipment, name='track_shipment'),
    path('review/<int:shipment_id>/', views.add_review, name='add_review'),
    path('payment/<int:shipment_id>/', views.payment_page, name='payment_page'),
    path('payment-success/', views.payment_success, name='payment_success'),
    
    # Admin URLs
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('accept-shipment/<int:shipment_id>/', views.accept_shipment, name='accept_shipment'),
    path('reject-shipment/<int:shipment_id>/', views.reject_shipment, name='reject_shipment'),
    path('mark-resolved/<int:message_id>/', views.mark_message_resolved, name='mark_message_resolved'),
    
    # Driver URLs
    path('driver-dashboard/', views.driver_dashboard, name='driver_dashboard'),
    path('update-status/<int:shipment_id>/', views.update_shipment_status, name='update_status'),
]