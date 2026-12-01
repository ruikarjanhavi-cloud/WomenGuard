from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.files.base import ContentFile
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from urllib.parse import quote
import base64

from .models import UserProfile, SOSAlert, EmergencyContact


# =========================
# REGISTER
# =========================

def register(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone = request.POST.get('phone')
        emergency_contact = request.POST.get('emergency_contact')
        photo_data = request.POST.get('photo')

        if User.objects.filter(username=username).exists():

            messages.error(
                request,
                'Username already exists!'
            )

            return redirect('register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        profile = UserProfile.objects.create(
            user=user,
            phone=phone,
            emergency_contact=emergency_contact
        )

        if photo_data:

            format, imgstr = photo_data.split(';base64,')
            image_data = base64.b64decode(imgstr)

            profile.photo.save(
                f'{username}.jpg',
                ContentFile(image_data),
                save=True
            )

        messages.success(
            request,
            'Account created successfully!'
        )

        return redirect('login')

    return render(
        request,
        'register.html'
    )


# =========================
# LOGIN
# =========================

def user_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            if user.is_staff:
                return redirect('admin_dashboard')

            return redirect('dashboard')

        else:

            messages.error(
                request,
                'Invalid username or password!'
            )

            return redirect('login')

    return render(
        request,
        'login.html'
    )


# =========================
# DASHBOARD
# =========================

@login_required
def dashboard(request):

    profile = UserProfile.objects.get(
        user=request.user
    )

    sos_alerts = SOSAlert.objects.filter(
        user=request.user
    ).order_by('-created_at')

    emergency_contacts = EmergencyContact.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(
        request,
        'dashboard.html',
        {
            'profile': profile,
            'sos_alerts': sos_alerts,
            'emergency_contacts': emergency_contacts
        }
    )


# =========================
# LOGOUT
# =========================

def user_logout(request):

    logout(request)

    return redirect('login')


# =========================
# SOS ALERT + WHATSAPP
# =========================

@login_required
def sos_alert(request):

    if request.method == 'POST':

        latitude = request.POST.get('latitude')
        longitude = request.POST.get('longitude')

        SOSAlert.objects.create(
            user=request.user,
            latitude=latitude,
            longitude=longitude
        )

        emergency_contacts = EmergencyContact.objects.filter(
            user=request.user
        )

        map_link = (
            "https://www.google.com/maps?q="
            + str(latitude)
            + ","
            + str(longitude)
        )

        message = (
            "🚨 EMERGENCY SOS ALERT!\n\n"
            + request.user.username
            + " needs immediate help.\n\n"
            "📍 Current Location:\n"
            + map_link
            + "\n\n"
            "Please help immediately."
        )

        encoded_message = quote(message)

        contacts_with_links = []

        for contact in emergency_contacts:

            whatsapp_url = (
                "https://wa.me/91"
                + contact.phone
                + "?text="
                + encoded_message
            )

            contacts_with_links.append({
                'name': contact.name,
                'phone': contact.phone,
                'relation': contact.relation,
                'whatsapp_url': whatsapp_url
            })

        return render(
            request,
            'sos_contacts.html',
            {
                'contacts': contacts_with_links,
                'latitude': latitude,
                'longitude': longitude
            }
        )

    return redirect('dashboard')


# =========================
# ADD EMERGENCY CONTACT
# =========================

@login_required
def add_emergency_contact(request):

    if request.method == 'POST':

        name = request.POST.get(
            'name',
            ''
        ).strip()

        phone = request.POST.get(
            'phone',
            ''
        ).strip()

        relation = request.POST.get(
            'relation',
            ''
        ).strip()

        if not name or not phone or not relation:

            messages.error(
                request,
                'Please fill all emergency contact fields!'
            )

            return redirect('dashboard')

        if not phone.isdigit() or len(phone) != 10:

            messages.error(
                request,
                'Phone number must contain exactly 10 digits!'
            )

            return redirect('dashboard')

        if EmergencyContact.objects.filter(
            user=request.user,
            phone=phone
        ).exists():

            messages.error(
                request,
                'This emergency contact is already added!'
            )

            return redirect('dashboard')

        EmergencyContact.objects.create(
            user=request.user,
            name=name,
            phone=phone,
            relation=relation
        )

        messages.success(
            request,
            'Emergency contact added successfully!'
        )

        return redirect('dashboard')

    return redirect('dashboard')


# =========================
# DELETE EMERGENCY CONTACT
# =========================

@login_required
def delete_emergency_contact(request, contact_id):

    if request.method == 'POST':

        contact = EmergencyContact.objects.get(
            id=contact_id,
            user=request.user
        )

        contact.delete()

        messages.success(
            request,
            'Emergency contact deleted successfully!'
        )

    return redirect('dashboard')


# =========================
# EDIT PROFILE
# =========================

@login_required
def edit_profile(request):

    profile = UserProfile.objects.get(
        user=request.user
    )

    if request.method == 'POST':

        email = request.POST.get(
            'email',
            ''
        ).strip()

        phone = request.POST.get(
            'phone',
            ''
        ).strip()

        emergency_contact = request.POST.get(
            'emergency_contact',
            ''
        ).strip()

        if not phone.isdigit() or len(phone) != 10:

            messages.error(
                request,
                'Phone number must contain exactly 10 digits!'
            )

            return redirect('dashboard')

        if emergency_contact:

            if (
                not emergency_contact.isdigit()
                or len(emergency_contact) != 10
            ):

                messages.error(
                    request,
                    'Emergency number must contain exactly 10 digits!'
                )

                return redirect('dashboard')

        request.user.email = email
        request.user.save()

        profile.phone = phone
        profile.emergency_contact = emergency_contact

        if request.FILES.get('photo'):

            profile.photo = request.FILES.get('photo')

        profile.save()

        messages.success(
            request,
            'Profile updated successfully!'
        )

        return redirect('dashboard')

    return render(
        request,
        'edit_profile.html',
        {
            'profile': profile
        }
    )

# =========================
# ADMIN DASHBOARD
# =========================

@login_required
def admin_dashboard(request):

    if not request.user.is_staff:
        return redirect('dashboard')

    users = User.objects.all().order_by('-date_joined')

    return render(
        request,
        'admin_dashboard.html',
        {
            'users': users
        }
    )

# =========================
# DELETE USER
# =========================

@login_required
def delete_user(request, user_id):

    if not request.user.is_staff:
        return redirect('dashboard')

    user = User.objects.get(id=user_id)

    if user == request.user:
        messages.error(request, "You cannot delete yourself!")
        return redirect('admin_dashboard')

    user.delete()

    messages.success(request, "User deleted successfully!")

    return redirect('admin_dashboard')