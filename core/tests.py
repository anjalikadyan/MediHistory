from django.test import TestCase
from django.urls import reverse
from .models import User, Patient

class MediHistoryBasicTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_patient_id_generated(self):
        user = User.objects.create_user(username="testpatient", password="Testpass123!")
        patient = Patient.objects.create(user=user, full_name="Test Patient")
        self.assertTrue(patient.patient_id.startswith("MH-"))
