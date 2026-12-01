from django.urls import path
from . import views

urlpatterns = [
    path('', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.user_logout, name='logout'),
    path('sos/', views.sos_alert, name='sos'),

    path(
        'add-emergency-contact/',
        views.add_emergency_contact,
        name='add_emergency_contact'
    ),

    path(
        'delete-emergency-contact/<int:contact_id>/',
        views.delete_emergency_contact,
        name='delete_emergency_contact'
    ),

    path(
        'edit-profile/',
        views.edit_profile,
        name='edit_profile'
    ),

    path(
        'admin-dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),
    path(
    'delete-user/<int:user_id>/',
    views.delete_user,
    name='delete_user'
),
]