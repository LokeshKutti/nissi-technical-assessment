"""Which address runs which view."""
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .views import beds, cleaning, general, issues, users, washing

urlpatterns = [
    path('', general.home, name='home'),
    path('login/', LoginView.as_view(redirect_authenticated_user=True), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),

    path('dashboard/', general.user_dashboard, name='user_dashboard'),
    path('admin-dashboard/', general.admin_dashboard, name='admin_dashboard'),
    path('location/', general.location, name='location'),

    path('users/', users.user_list, name='user_list'),
    path('users/add/', users.user_form, name='user_add'),
    path('users/<int:pk>/', users.user_detail, name='user_detail'),
    path('users/<int:pk>/edit/', users.user_form, name='user_edit'),
    path('users/<int:pk>/toggle/', users.user_toggle, name='user_toggle'),

    path('cleaning/', cleaning.cleaning_list, name='cleaning_list'),
    path('cleaning/add/', cleaning.schedule_form, name='schedule_add'),
    path('cleaning/<int:pk>/', cleaning.cleaning_detail, name='cleaning_detail'),
    path('cleaning/<int:pk>/edit/', cleaning.schedule_form, name='schedule_edit'),
    path('cleaning/<int:pk>/start/', cleaning.cleaning_start, name='cleaning_start'),
    path('cleaning/<int:pk>/submit/', cleaning.cleaning_submit, name='cleaning_submit'),
    path('cleaning/<int:pk>/request-change/', cleaning.change_request_create, name='change_request_create'),
    path('cleaning/<int:pk>/verify/<str:decision>/', cleaning.cleaning_verify, name='cleaning_verify'),
    path('change-requests/<int:pk>/<str:decision>/', cleaning.change_request_decide, name='change_request_decide'),

    path('washing/', washing.washing, name='washing'),
    path('washing/start/', washing.washing_start, name='washing_start'),
    path('washing/release/', washing.washing_release, name='washing_release'),

    path('beds/', beds.bed_list, name='bed_list'),
    path('beds/add/', beds.bed_add, name='bed_add'),
    path('beds/<int:pk>/assign/', beds.bed_assign, name='bed_assign'),
    path('beds/<int:pk>/vacate/', beds.bed_vacate, name='bed_vacate'),

    path('issues/', issues.issue_list, name='issue_list'),
    path('issues/new/', issues.issue_create, name='issue_create'),
    path('issues/<int:pk>/', issues.issue_detail, name='issue_detail'),
    path('issues/<int:pk>/forward/', issues.issue_forward, name='issue_forward'),
]
