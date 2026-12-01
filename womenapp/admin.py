from django.contrib import admin
from .models import UserProfile, SOSAlert, EmergencyContact


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'phone',
        'emergency_contact',
        'created_at'
    )


@admin.register(SOSAlert)
class SOSAlertAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'latitude',
        'longitude',
        'created_at'
    )


@admin.register(EmergencyContact)
class EmergencyContactAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'name',
        'phone',
        'relation',
        'created_at'
    )

