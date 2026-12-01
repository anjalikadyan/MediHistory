# MediHistory – Clinic Patient Case-Taking System

A Django-based clinic workspace for patient registration, medical history, consultations, appointments, speech-to-text documentation and OCR document extraction.

## Requirements
- Python 3.10+
- Windows / macOS / Linux
- Internet connection for Bootstrap CDN (or download Bootstrap for offline use)
- Optional: Tesseract OCR installed locally for image/scanned-PDF OCR

## Windows PowerShell setup

1. Extract the ZIP.
2. Open the extracted `MediHistory` folder in VS Code.
3. Open Terminal > New Terminal.
4. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt and run:
`.venv\Scripts\activate.bat`

5. Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

6. Create database migrations and migrate:

```powershell
python manage.py makemigrations core
python manage.py migrate
```

7. Create an administrator:

```powershell
python manage.py createsuperuser
```

8. Start the server:

```powershell
python manage.py runserver
```

9. Open:
- Website: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## Creating doctor and receptionist accounts

Public registration intentionally creates PATIENT accounts only. Create staff accounts through Django Admin:
1. Log in at `/admin/` using your superuser.
2. Open Users > Add user.
3. Set username and password.
4. In the user change page, set Role to DOCTOR or RECEPTIONIST.
5. Save.

The superuser can access staff features through the ADMIN role. If creating a normal user manually, set the role explicitly.

## Speech-to-text
Open a consultation detail page and use the microphone controls. Browser support varies. The browser may use a remote speech recognition service; obtain consent and do not dictate real patient data unless the service is approved for that purpose. Text is editable before saving.

## OCR setup (Windows)
1. Install Tesseract OCR from a trusted official distribution, such as the UB Mannheim Windows installer.
2. Ensure `tesseract.exe` is on PATH.
3. Restart VS Code.
4. Install Python dependencies (already covered by requirements).
5. Upload a JPG/PNG/TIFF or PDF and choose Run OCR.

For a scanned PDF, the app renders pages and runs OCR. For a text-based PDF, it extracts embedded text. OCR results are drafts and must be reviewed.

## Important usage notes
- Public patient registration creates a patient account and linked patient profile.
- Staff accounts should be created by an administrator.
- Doctors can create consultations; patients can see their own linked patient profile and consultation records.
- Sample records are provided for setup verification; do not mistake them for actual patient records.
- This is an educational prototype, not a certified electronic health record or medical device.
- Do not deploy with `DEBUG=True`, the sample secret key, or SQLite for a production multi-user deployment.
- Before real clinical use, obtain professional security/privacy review, implement production-grade authorization, encrypted backups, retention policies, audit monitoring and appropriate consent workflows.

## Useful Django commands

```powershell
python manage.py check
python manage.py test
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```


## Prepare clinic workspace accounts and initial records

After running migrations, execute:

```powershell
python manage.py setup_clinic
```

Clinic login accounts:
- Administrator: `clinic_admin` / `ClinicAdmin@2026`
- Doctor: `dr.aarav` / `Doctor@2026`
- Receptionist: `frontdesk.riya` / `Reception@2026`

The seed command prepares administrator, doctor and reception access accounts and creates sample patient, consultation and appointment records for initial system verification. Replace sample records with verified clinic records only after your deployment and privacy controls are approved.

The seed command can be run more than once without intentionally duplicating its sample records.


## Voice-to-text and themes
- All authenticated roles (administrator, doctor, receptionist and patient) get Speak controls below text areas.
- Speech input supports English (India), Hindi, Punjabi and English (US), subject to browser speech-recognition support. Dictation writes text in the selected spoken language; it does not translate between languages.
- Consultation pages retain the dedicated voice-note recorder for saving a transcript to a consultation.
- Microphone permissions and recognition availability vary by browser. Some browsers process audio through a vendor service. Obtain consent and use only approved services for any real patient data.
- Every account has a Light/Dark toggle in the header and matching choices in My profile. Theme preference is stored on the user account.
- Apply the new database field with:

```powershell
python manage.py makemigrations core
python manage.py migrate
```
