import random
import string
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import JsonResponse
from .models import *
from .forms import *

def home(request):
    stats = {
        'total_shipments': Shipment.objects.count(),
        'delivered_shipments': Shipment.objects.filter(status='Delivered').count(),
        'active_drivers': Driver.objects.filter(is_available=True).count(),
    }
    return render(request, 'home.html', {'stats': stats})

def services(request):
    services_data = {
        'express_delivery': True,
        'warehousing': True,
        'rates': [
            {'weight': '0-5kg', 'price': '₹50 - ₹150', 'packing': 'Envelope / Small Box'},
            {'weight': '6-15kg', 'price': '₹150 - ₹400', 'packing': 'Medium Carton'},
            {'weight': '16-30kg', 'price': '₹400 - ₹800', 'packing': 'Large Carton'},
            {'weight': '31-50kg', 'price': '₹800 - ₹1200', 'packing': 'Heavy-Duty Box'},
            {'weight': '50+kg', 'price': 'Custom Quote', 'packing': 'Custom Pallet'},
        ]
    }
    return render(request, 'services.html', {'services': services_data})

def about(request):
    return render(request, 'about.html')

def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thank you for your message! We will get back to you within 24 hours.')
            return redirect('contact')
    else:
        form = ContactForm()
    
    return render(request, 'contact.html', {'form': form})

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password1']
            )
            Customer.objects.create(
                user=user,
                phone=form.cleaned_data['phone'],
                address=form.cleaned_data['address']
            )
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegisterForm()
    return render(request, 'register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            
            # Redirect based on user type
            if user.is_staff:
                return redirect('admin_dashboard')
            elif hasattr(user, 'driver'):
                return redirect('driver_dashboard')
            else:
                return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'login.html')

def user_logout(request):
    """Simple logout view that works with GET requests"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')

@login_required
def dashboard(request):
    shipments = Shipment.objects.filter(customer=request.user).order_by('-created_at')
    
    # Statistics for dashboard
    total_shipments = shipments.count()
    pending_shipments = shipments.filter(status='Pending').count()
    delivered_shipments = shipments.filter(status='Delivered').count()
    
    context = {
        'shipments': shipments,
        'total_shipments': total_shipments,
        'pending_shipments': pending_shipments,
        'delivered_shipments': delivered_shipments,
    }
    return render(request, 'dashboard.html', context)

@login_required
def new_shipment(request):
    if request.method == 'POST':
        form = ShipmentForm(request.POST)
        if form.is_valid():
            shipment = form.save(commit=False)
            shipment.customer = request.user
            # Generate unique tracking ID
            shipment.tracking_id = 'TRK' + ''.join(random.choices(string.digits, k=8))
            shipment.save()
            
            # Create initial tracking record
            Tracking.objects.create(
                shipment=shipment,
                status='Shipment Created - Waiting for admin approval',
                location=shipment.pickup_location
            )
            
            messages.success(request, f'Shipment created successfully! Your tracking ID is: {shipment.tracking_id}')
            return redirect('dashboard')
    else:
        form = ShipmentForm()
    
    return render(request, 'new_shipment.html', {'form': form})

@login_required
def track_shipment(request):
    tracking_info = None
    shipment_details = None
    
    if request.method == 'POST':
        tracking_id = request.POST.get('tracking_id')
        try:
            shipment_details = Shipment.objects.get(tracking_id=tracking_id)
            tracking_info = Tracking.objects.filter(shipment=shipment_details).order_by('-updated_at')
        except Shipment.DoesNotExist:
            messages.error(request, 'Tracking ID not found! Please check and try again.')
    
    return render(request, 'track.html', {
        'tracking_info': tracking_info,
        'shipment_details': shipment_details
    })

@login_required
def add_review(request, shipment_id):
    shipment = get_object_or_404(Shipment, id=shipment_id, customer=request.user)
    
    if shipment.status != 'Delivered':
        messages.error(request, 'You can only review delivered shipments.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.customer = request.user
            review.shipment = shipment
            review.save()
            messages.success(request, 'Thank you for your review!')
            return redirect('dashboard')
    else:
        form = ReviewForm()
    
    return render(request, 'review.html', {'form': form, 'shipment': shipment})

@login_required
def payment_page(request, shipment_id):
    shipment = get_object_or_404(Shipment, id=shipment_id, customer=request.user)
    
    # Calculate amount based on weight (you can modify this logic)
    if shipment.quantity <= 5:
        amount = 150
    elif shipment.quantity <= 15:
        amount = 400
    elif shipment.quantity <= 30:
        amount = 800
    else:
        amount = 1200
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        
        # Create payment record
        payment = Payment.objects.create(
            shipment=shipment,
            amount=amount,
            payment_method=payment_method,
            payment_status='completed' if payment_method != 'cod' else 'pending'
        )
        
        if payment_method == 'cod':
            messages.success(request, 'Order confirmed! Pay when your shipment is delivered.')
        else:
            messages.success(request, f'Payment of ₹{amount} completed successfully!')
        
        return redirect('dashboard')
    
    return render(request, 'payment.html', {
        'shipment': shipment,
        'amount': amount
    })

def payment_success(request):
    messages.success(request, 'Payment completed successfully!')
    return redirect('dashboard')

# Admin Views
def is_admin(user):
    return user.is_staff

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    # Statistics
    total_shipments = Shipment.objects.count()
    pending_shipments = Shipment.objects.filter(status='Pending').count()
    delivered_shipments = Shipment.objects.filter(status='Delivered').count()
    total_drivers = Driver.objects.count()
    active_drivers = Driver.objects.filter(is_available=True).count()
    new_messages = ContactMessage.objects.filter(is_resolved=False).count()
    
    # Recent data
    pending_shipments_list = Shipment.objects.filter(status='Pending').order_by('-created_at')
    recent_shipments = Shipment.objects.all().order_by('-created_at')[:10]
    contact_messages = ContactMessage.objects.filter(is_resolved=False).order_by('-created_at')
    drivers = Driver.objects.all().order_by('-created_at')
    
    if request.method == 'POST' and 'add_driver' in request.POST:
        driver_form = DriverForm(request.POST)
        if driver_form.is_valid():
            # Create user account for driver
            user = User.objects.create_user(
                username=driver_form.cleaned_data['username'],
                password=driver_form.cleaned_data['password']
            )
            # Create driver profile
            driver = driver_form.save(commit=False)
            driver.user = user
            driver.save()
            messages.success(request, f'Driver {driver.name} added successfully!')
            return redirect('admin_dashboard')
    else:
        driver_form = DriverForm()
    
    context = {
        'total_shipments': total_shipments,
        'pending_shipments': pending_shipments,
        'delivered_shipments': delivered_shipments,
        'total_drivers': total_drivers,
        'active_drivers': active_drivers,
        'new_messages': new_messages,
        'pending_shipments_list': pending_shipments_list,
        'recent_shipments': recent_shipments,
        'contact_messages': contact_messages,
        'drivers': drivers,
        'driver_form': driver_form,
    }
    return render(request, 'admin_dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def accept_shipment(request, shipment_id):
    shipment = get_object_or_404(Shipment, id=shipment_id)
    
    if request.method == 'POST':
        driver_id = request.POST.get('driver')
        if driver_id:
            driver = get_object_or_404(Driver, id=driver_id)
            shipment.driver = driver
            shipment.status = 'Accepted'
            shipment.save()
            
            Tracking.objects.create(
                shipment=shipment,
                status=f'Shipment Accepted - Assigned to driver {driver.name}',
                location=shipment.pickup_location
            )
            
            messages.success(request, f'Shipment #{shipment.tracking_id} accepted and assigned to {driver.name}')
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Please select a driver.')
    
    # Get available drivers in the same location as pickup
    available_drivers = Driver.objects.filter(
        location=shipment.pickup_location,
        is_available=True
    )
    
    return render(request, 'accept_shipment.html', {
        'shipment': shipment,
        'drivers': available_drivers
    })

@login_required
@user_passes_test(is_admin)
def reject_shipment(request, shipment_id):
    shipment = get_object_or_404(Shipment, id=shipment_id)
    shipment.status = 'Rejected'
    shipment.save()
    
    Tracking.objects.create(
        shipment=shipment,
        status='Shipment Rejected by Admin',
        location=shipment.pickup_location
    )
    
    messages.success(request, f'Shipment #{shipment.tracking_id} has been rejected.')
    return redirect('admin_dashboard')

@login_required
@user_passes_test(is_admin)
def mark_message_resolved(request, message_id):
    message = get_object_or_404(ContactMessage, id=message_id)
    message.is_resolved = True
    message.save()
    messages.success(request, 'Message marked as resolved.')
    return redirect('admin_dashboard')

# Driver Views
@login_required
def driver_dashboard(request):
    if not hasattr(request.user, 'driver'):
        messages.error(request, 'Access denied. Driver account required.')
        return redirect('dashboard')
    
    driver = request.user.driver
    assigned_shipments = Shipment.objects.filter(
        driver=driver, 
        status__in=['Accepted', 'In Transit']
    ).order_by('-created_at')
    
    delivered_shipments = Shipment.objects.filter(
        driver=driver,
        status='Delivered'
    ).count()
    
    context = {
        'driver': driver,
        'shipments': assigned_shipments,
        'delivered_count': delivered_shipments,
    }
    return render(request, 'driver_dashboard.html', context)

@login_required
def update_shipment_status(request, shipment_id):
    if not hasattr(request.user, 'driver'):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    shipment = get_object_or_404(Shipment, id=shipment_id, driver=request.user.driver)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['In Transit', 'Delivered']:
            shipment.status = new_status
            
            if new_status == 'Delivered':
                shipment.driver.is_available = True
            
            shipment.save()
            
            status_messages = {
                'In Transit': 'Shipment is out for delivery',
                'Delivered': 'Shipment delivered successfully'
            }
            
            Tracking.objects.create(
                shipment=shipment,
                status=status_messages[new_status],
                location=shipment.delivery_location if new_status == 'Delivered' else 'In Transit'
            )
            
            messages.success(request, f'Shipment status updated to {new_status}')
            return redirect('driver_dashboard')
    
    return render(request, 'update_status.html', {'shipment': shipment})

@login_required
def track_shipment(request):
    tracking_info = None
    shipment_details = None
    
    if request.method == 'POST':
        tracking_id = request.POST.get('tracking_id')
        try:
            shipment_details = Shipment.objects.get(tracking_id=tracking_id)
            tracking_info = Tracking.objects.filter(shipment=shipment_details).order_by('-updated_at')
        except Shipment.DoesNotExist:
            messages.error(request, 'Tracking ID not found! Please check and try again.')
    
    return render(request, 'track_shipment.html', {  # Make sure this matches your template name
        'tracking_info': tracking_info,
        'shipment_details': shipment_details
    })
    
def report(request):
    return render(request,'report.html')