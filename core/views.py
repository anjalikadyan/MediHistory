from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count
from django.http import HttpResponseForbidden, FileResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme
from .models import User, Patient, Consultation, MedicalHistory, MedicalDocument, OCRRecord, VoiceNote, Appointment, AuditLog, Notification
from .forms import RegisterForm, PatientForm, ConsultationForm, MedicalHistoryForm, MedicalDocumentForm, AppointmentForm
from .permissions import staff_required, doctor_required
from .ocr import extract_text


def create_notification(user, title, message, link=""):
    if user and user.is_active:
        Notification.objects.create(recipient=user, title=title, message=message, link=link)

def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "home.html")

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Patient.objects.create(
                user=user, full_name=user.get_full_name(), phone=user.phone,
                email=user.email, created_by=user
            )
            login(request, user)
            messages.success(request, "Your patient account has been created.")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "form.html", {"form": form, "title": "Patient registration"})

@login_required
def dashboard(request):
    user = request.user
    if user.role == User.Role.PATIENT and not user.is_superuser:
        patient = getattr(user, "patient_profile", None)
        if not patient:
            patient = Patient.objects.create(user=user, full_name=user.get_full_name() or user.username, created_by=user)
        consultations = Consultation.objects.filter(patient=patient)
        context = {"patient": patient, "consultations": consultations[:5],
                   "appointments": Appointment.objects.filter(patient=patient)[:5],
                   "documents": patient.documents.all()[:5]}
    else:
        patients = Patient.objects.all()
        consultations = Consultation.objects.all()
        if user.role == User.Role.DOCTOR:
            consultations = consultations.filter(doctor=user)
        context = {
            "patient_count": patients.count(),
            "consultation_count": consultations.count(),
            "today_appointments": Appointment.objects.filter(appointment_date=timezone.localdate()).count(),
            "recent_consultations": consultations[:8],
            "recent_patients": patients[:8],
        }
    context["unread_notifications"] = Notification.objects.filter(recipient=user, is_read=False).count()
    context["notifications"] = Notification.objects.filter(recipient=user)[:5]
    return render(request, "dashboard.html", context)

@login_required
def patient_list(request):
    if request.user.role == User.Role.PATIENT and not request.user.is_superuser:
        return redirect("patient_detail", pk=request.user.patient_profile.pk)
    query = request.GET.get("q", "").strip()
    patients = Patient.objects.all()
    if query:
        patients = patients.filter(Q(full_name__icontains=query) | Q(patient_id__icontains=query) | Q(phone__icontains=query))
    return render(request, "patients/list.html", {"patients": patients, "query": query})

@staff_required
def patient_create(request):
    if request.method == "POST":
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save(commit=False)
            patient.created_by = request.user
            patient.save()
            AuditLog.objects.create(user=request.user, patient=patient, action="Patient created")
            messages.success(request, "Patient registered successfully.")
            return redirect("patient_detail", pk=patient.pk)
    else:
        form = PatientForm()
    return render(request, "form.html", {"form": form, "title": "Register patient"})

@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.user.role == User.Role.PATIENT and not request.user.is_superuser and patient.user_id != request.user.id:
        return HttpResponseForbidden("You cannot access this patient record.")
    consultations = patient.consultations.all()
    documents = patient.documents.all()
    history, _ = MedicalHistory.objects.get_or_create(patient=patient)
    return render(request, "patients/detail.html", {
        "patient": patient, "consultations": consultations, "documents": documents, "history": history
    })

@doctor_required
def consultation_create(request):
    if request.method == "POST":
        form = ConsultationForm(request.POST)
        if form.is_valid():
            consultation = form.save(commit=False)
            consultation.doctor = request.user
            if request.user.role == User.Role.DOCTOR:
                consultation.save()
            else:
                consultation.save()
            AuditLog.objects.create(user=request.user, patient=consultation.patient, action="Consultation created")
            if consultation.patient.user:
                create_notification(consultation.patient.user, "Consultation added",
                                    "A consultation record was added to your patient profile.",
                                    f"/consultations/{consultation.pk}/")
            messages.success(request, "Consultation saved.")
            return redirect("consultation_detail", pk=consultation.pk)
    else:
        form = ConsultationForm()
    return render(request, "form.html", {"form": form, "title": "New consultation"})

@login_required
def consultation_detail(request, pk):
    consultation = get_object_or_404(Consultation.objects.select_related("patient", "doctor"), pk=pk)
    if request.user.role == User.Role.PATIENT and not request.user.is_superuser and consultation.patient.user_id != request.user.id:
        return HttpResponseForbidden("You cannot access this consultation.")
    if request.user.role == User.Role.DOCTOR and consultation.doctor_id != request.user.id:
        return HttpResponseForbidden("You cannot access this consultation.")
    return render(request, "consultations/detail.html", {"consultation": consultation})

@doctor_required
def medical_history_edit(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    history, _ = MedicalHistory.objects.get_or_create(patient=patient)
    if request.method == "POST":
        form = MedicalHistoryForm(request.POST, instance=history)
        if form.is_valid():
            form.save()
            AuditLog.objects.create(user=request.user, patient=patient, action="Medical history updated")
            messages.success(request, "Medical history updated.")
            return redirect("patient_detail", pk=patient.pk)
    else:
        form = MedicalHistoryForm(instance=history)
    return render(request, "form.html", {"form": form, "title": f"Medical history: {patient.full_name}"})

@login_required
def document_upload(request):
    if request.method == "POST":
        form = MedicalDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            if request.user.role == User.Role.PATIENT and not request.user.is_superuser and document.patient.user_id != request.user.id:
                return HttpResponseForbidden("You cannot upload to another patient's record.")
            document.uploaded_by = request.user
            document.save()
            OCRRecord.objects.create(document=document)
            AuditLog.objects.create(user=request.user, patient=document.patient, action="Document uploaded")
            if document.patient.user and document.patient.user_id != request.user.id:
                create_notification(document.patient.user, "Medical document uploaded",
                                    f"A document was added to your record: {document.title}.",
                                    f"/documents/{document.pk}/ocr/")
            messages.success(request, "Document uploaded. You can now run OCR.")
            return redirect("ocr_result", pk=document.pk)
    else:
        form = MedicalDocumentForm()
        if request.user.role == User.Role.PATIENT:
            form.fields["patient"].queryset = Patient.objects.filter(user=request.user)
    return render(request, "form.html", {"form": form, "title": "Upload medical document", "multipart": True})

@login_required
def ocr_result(request, pk):
    document = get_object_or_404(MedicalDocument, pk=pk)
    if request.user.role == User.Role.PATIENT and not request.user.is_superuser and document.patient.user_id != request.user.id:
        return HttpResponseForbidden("You cannot access this document.")
    record, _ = OCRRecord.objects.get_or_create(document=document)
    if request.method == "POST" and "save_review" in request.POST:
        record.reviewed_text = request.POST.get("reviewed_text", "")
        record.status = OCRRecord.Status.REVIEWED
        record.verified_by = request.user
        record.save()
        messages.success(request, "Reviewed text saved.")
        return redirect("ocr_result", pk=document.pk)
    if request.method == "POST":
        try:
            text = extract_text(document.file.path)
            record.extracted_text = text
            record.reviewed_text = text
            record.status = OCRRecord.Status.PROCESSED
            record.error_message = ""
            record.processed_at = timezone.now()
        except Exception as exc:
            record.status = OCRRecord.Status.FAILED
            record.error_message = str(exc)
        record.save()
        if record.status == OCRRecord.Status.PROCESSED:
            messages.success(request, "Text extraction completed. Please review it.")
        else:
            messages.error(request, record.error_message)
        return redirect("ocr_result", pk=document.pk)
    return render(request, "documents/ocr_result.html", {"document": document, "record": record})

@login_required
def document_download(request, pk):
    document = get_object_or_404(MedicalDocument, pk=pk)
    if request.user.role == User.Role.PATIENT and not request.user.is_superuser and document.patient.user_id != request.user.id:
        return HttpResponseForbidden("Access denied.")
    if request.user.role == User.Role.DOCTOR and not document.patient.consultations.filter(doctor=request.user).exists():
        return HttpResponseForbidden("Access denied.")
    return FileResponse(document.file.open("rb"), as_attachment=True, filename=document.file.name.split("/")[-1])

@login_required
def save_voice_note(request, consultation_id):
    if request.method != "POST":
        return redirect("dashboard")
    consultation = get_object_or_404(Consultation, pk=consultation_id)
    if request.user.role == User.Role.PATIENT:
        if consultation.patient.user_id != request.user.id:
            return HttpResponseForbidden("Access denied.")
        speaker = "PATIENT"
    elif request.user.role in [User.Role.DOCTOR, User.Role.ADMIN, User.Role.RECEPTIONIST]:
        if request.user.role == User.Role.DOCTOR and consultation.doctor_id != request.user.id:
            return HttpResponseForbidden("Access denied.")
        speaker = "DOCTOR"
    else:
        return HttpResponseForbidden("Access denied.")
    text = request.POST.get("transcribed_text", "").strip()
    if text:
        VoiceNote.objects.create(consultation=consultation, speaker_role=speaker,
                                 language=request.POST.get("language", "en-IN"),
                                 transcribed_text=text, created_by=request.user)
        messages.success(request, "Transcribed note saved.")
    return redirect("consultation_detail", pk=consultation.pk)

@login_required
def appointment_list(request):
    appointments = Appointment.objects.select_related("patient", "doctor")
    if request.user.role == User.Role.PATIENT:
        appointments = appointments.filter(patient__user=request.user)
    elif request.user.role == User.Role.DOCTOR:
        appointments = appointments.filter(doctor=request.user)
    return render(request, "appointments/list.html", {"appointments": appointments})

@staff_required
def appointment_create(request):
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.doctor = request.user if request.user.role == User.Role.DOCTOR else None
            appointment.save()
            messages.success(request, "Appointment created.")
            return redirect("appointment_list")
    else:
        form = AppointmentForm()
    return render(request, "form.html", {"form": form, "title": "Create appointment"})

@login_required
def notification_list(request):
    notifications = Notification.objects.filter(recipient=request.user)
    if request.method == "POST":
        notifications.filter(is_read=False).update(is_read=True)
        return redirect("notification_list")
    return render(request, "notifications/list.html", {"notifications": notifications})

@login_required
def profile(request):
    return render(request, "profile.html")


@login_required
@require_POST
def update_theme(request):
    theme = request.POST.get("theme", "light")
    if theme not in ("light", "dark"):
        theme = "light"
    request.user.theme_preference = theme
    request.user.save(update_fields=["theme_preference"])
    next_url = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = "dashboard"
    return redirect(next_url)
