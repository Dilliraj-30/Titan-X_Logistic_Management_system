from django.contrib import admin
from .models import *

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'address']
    search_fields = ['user__username', 'phone']
    list_filter = ['user__date_joined']

@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'location', 'is_available', 'created_at']
    list_filter = ['location', 'is_available', 'created_at']
    search_fields = ['name', 'phone', 'license_number']

@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ['tracking_id', 'customer', 'pickup_location', 'delivery_location', 'status', 'driver', 'created_at']
    list_filter = ['status', 'pickup_location', 'delivery_location', 'created_at']
    search_fields = ['tracking_id', 'customer__username', 'product_name']
    readonly_fields = ['created_at']

@admin.register(Tracking)
class TrackingAdmin(admin.ModelAdmin):
    list_display = ['shipment', 'status', 'location', 'updated_at']
    list_filter = ['status', 'updated_at']
    search_fields = ['shipment__tracking_id']
    readonly_fields = ['updated_at']

@admin.register(CustomerReview)
class CustomerReviewAdmin(admin.ModelAdmin):
    list_display = ['customer', 'shipment', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['customer__username', 'shipment__tracking_id']

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'phone', 'is_resolved', 'created_at']
    list_filter = ['is_resolved', 'created_at']
    search_fields = ['name', 'email', 'phone']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['shipment', 'amount', 'payment_method', 'payment_status', 'created_at']
    list_filter = ['payment_method', 'payment_status', 'created_at']
    search_fields = ['shipment__tracking_id', 'transaction_id']