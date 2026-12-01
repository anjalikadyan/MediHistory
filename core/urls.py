from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("profile/", views.profile, name="profile"),
    path("preferences/theme/", views.update_theme, name="update_theme"),
    path("notifications/", views.notification_list, name="notification_list"),
    path("patients/", views.patient_list, name="patient_list"),
    path("patients/add/", views.patient_create, name="patient_create"),
    path("patients/<int:pk>/", views.patient_detail, name="patient_detail"),
    path("patients/<int:patient_id>/history/edit/", views.medical_history_edit, name="medical_history_edit"),
    path("consultations/add/", views.consultation_create, name="consultation_create"),
    path("consultations/<int:pk>/", views.consultation_detail, name="consultation_detail"),
    path("documents/upload/", views.document_upload, name="document_upload"),
    path("documents/<int:pk>/ocr/", views.ocr_result, name="ocr_result"),
    path("documents/<int:pk>/download/", views.document_download, name="document_download"),
    path("consultations/<int:consultation_id>/voice-note/", views.save_voice_note, name="save_voice_note"),
    path("appointments/", views.appointment_list, name="appointment_list"),
    path("appointments/add/", views.appointment_create, name="appointment_create"),
]
