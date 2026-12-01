from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Patient, Consultation, MedicalHistory, MedicalDocument, Appointment

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=False)
    phone = forms.CharField(max_length=20, required=False)

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        user.phone = self.cleaned_data.get("phone", "")
        user.role = User.Role.PATIENT
        if commit:
            user.save()
        return user

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ["full_name", "date_of_birth", "gender", "phone", "email", "address", "emergency_contact"]
        widgets = {"date_of_birth": forms.DateInput(attrs={"type": "date"})}

class ConsultationForm(forms.ModelForm):
    class Meta:
        model = Consultation
        fields = ["patient", "chief_complaint", "symptoms", "symptom_duration", "observations",
                  "clinical_notes", "diagnosis_notes", "treatment_notes", "follow_up_date", "status"]
        widgets = {
            "follow_up_date": forms.DateInput(attrs={"type": "date"}),
            "chief_complaint": forms.Textarea(attrs={"rows": 2}),
            "symptoms": forms.Textarea(attrs={"rows": 3}),
            "observations": forms.Textarea(attrs={"rows": 3}),
            "clinical_notes": forms.Textarea(attrs={"rows": 4}),
        }

class MedicalHistoryForm(forms.ModelForm):
    class Meta:
        model = MedicalHistory
        exclude = ["patient", "updated_at"]
        widgets = {field: forms.Textarea(attrs={"rows": 3}) for field in [
            "existing_conditions", "previous_illnesses", "previous_surgeries",
            "allergies", "current_medications", "family_history"
        ]}

class MedicalDocumentForm(forms.ModelForm):
    class Meta:
        model = MedicalDocument
        fields = ["patient", "consultation", "title", "document_type", "file"]

    def clean_file(self):
        f = self.cleaned_data["file"]
        allowed = {".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff"}
        import os
        ext = os.path.splitext(f.name)[1].lower()
        if ext not in allowed:
            raise forms.ValidationError("Upload a PDF or image file (JPG, PNG, TIFF).")
        if f.size > 10 * 1024 * 1024:
            raise forms.ValidationError("File must be 10 MB or smaller.")
        return f

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["patient", "appointment_date", "appointment_time", "reason", "status"]
        widgets = {
            "appointment_date": forms.DateInput(attrs={"type": "date"}),
            "appointment_time": forms.TimeInput(attrs={"type": "time"}),
        }
