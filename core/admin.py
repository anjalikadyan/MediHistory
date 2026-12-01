from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Patient, MedicalHistory, Consultation, MedicalDocument, OCRRecord, VoiceNote, Appointment, AuditLog, Notification

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("MediHistory", {"fields": ("role", "phone")}),)
    list_display = ("username", "email", "first_name", "last_name", "role", "is_staff")

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("patient_id", "full_name", "phone", "email", "created_at")
    search_fields = ("patient_id", "full_name", "phone")

@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ("patient", "doctor", "consultation_date", "status")
    list_filter = ("status", "consultation_date")

admin.site.register([MedicalHistory, MedicalDocument, OCRRecord, VoiceNote, Appointment, AuditLog, Notification])
