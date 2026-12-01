from datetime import date, time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import (
    User, Patient, MedicalHistory, Consultation, Appointment, Notification
)


class Command(BaseCommand):
    help = "Prepare MediHistory clinic access accounts and sample workspace records."

    def handle(self, *args, **options):
        def account(username, legacy_username, defaults, password):
            user = User.objects.filter(username=username).first()
            if user is None:
                user = User.objects.filter(username=legacy_username).first()
            if user is None:
                user = User(username=username)

            user.username = username
            for field, value in defaults.items():
                setattr(user, field, value)
            user.set_password(password)
            user.save()
            return user

        admin = account(
            "clinic_admin", "demo_admin",
            {
                "email": "admin@medihistory.local",
                "first_name": "Clinic",
                "last_name": "Administrator",
                "role": User.Role.ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "is_active": True,
            },
            "ClinicAdmin@2026",
        )
        doctor = account(
            "dr.aarav", "demo_doctor",
            {
                "email": "doctor@medihistory.local",
                "first_name": "Aarav",
                "last_name": "Sharma",
                "role": User.Role.DOCTOR,
                "phone": "9000000001",
                "is_staff": True,
                "is_superuser": False,
                "is_active": True,
            },
            "Doctor@2026",
        )
        receptionist = account(
            "frontdesk.riya", "demo_reception",
            {
                "email": "reception@medihistory.local",
                "first_name": "Riya",
                "last_name": "Kapoor",
                "role": User.Role.RECEPTIONIST,
                "phone": "9000000002",
                "is_staff": False,
                "is_superuser": False,
                "is_active": True,
            },
            "Reception@2026",
        )

        samples = [
            ("Aarav Mehta", "1992-04-12", "M", "9000000101", "aarav.patient@example.test",
             "Seasonal allergy symptoms", "Sneezing and nasal congestion for two days."),
            ("Priya Sharma", "1987-09-23", "F", "9000000102", "priya.patient@example.test",
             "Routine follow-up", "Reports for a routine follow-up visit."),
            ("Kabir Singh", "2001-01-08", "M", "9000000103", "kabir.patient@example.test",
             "Headache", "Reports intermittent headache for three days."),
            ("Meera Patel", "1978-06-17", "F", "9000000104", "meera.patient@example.test",
             "General consultation", "Patient requests review of previous reports."),
            ("Ishaan Verma", "1995-12-02", "M", "9000000105", "ishaan.patient@example.test",
             "Cough", "Reports dry cough for four days."),
        ]

        today = timezone.localdate()
        for idx, (name, dob, gender, phone, email, complaint, symptoms) in enumerate(samples):
            patient, _ = Patient.objects.get_or_create(
                email=email,
                defaults={
                    "full_name": name,
                    "date_of_birth": date.fromisoformat(dob),
                    "gender": gender,
                    "phone": phone,
                    "address": "Clinic sample address, India",
                    "created_by": admin,
                },
            )
            MedicalHistory.objects.get_or_create(
                patient=patient,
                defaults={
                    "existing_conditions": "Please confirm medical history with the patient.",
                    "allergies": "Not yet confirmed.",
                    "current_medications": "No medication recorded.",
                },
            )
            Consultation.objects.get_or_create(
                patient=patient,
                chief_complaint=complaint,
                defaults={
                    "doctor": doctor,
                    "symptoms": symptoms,
                    "symptom_duration": "2–4 days",
                    "observations": "Sample consultation note; clinician review required.",
                    "clinical_notes": "Sample record for workflow verification.",
                    "status": Consultation.Status.COMPLETED,
                    "consultation_date": timezone.now() - timedelta(days=idx + 1),
                },
            )
            Appointment.objects.get_or_create(
                patient=patient,
                doctor=doctor,
                appointment_date=today + timedelta(days=idx + 1),
                appointment_time=time(10 + idx, 30),
                defaults={
                    "reason": "Follow-up appointment",
                    "status": Appointment.Status.BOOKED,
                },
            )

        Notification.objects.get_or_create(
            recipient=doctor,
            title="Welcome to MediHistory",
            defaults={
                "message": "Welcome to the MediHistory clinic workspace. Review patient and appointment activity."
            },
        )

        self.stdout.write(self.style.SUCCESS(
            "Clinic access accounts are ready:\n"
            "Administrator: clinic_admin / ClinicAdmin@2026\n"
            "Doctor: dr.aarav / Doctor@2026\n"
            "Reception: frontdesk.riya / Reception@2026"
        ))
