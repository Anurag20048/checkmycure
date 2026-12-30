from unittest.mock import patch
from io import BytesIO
from PIL import Image
from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient
from .models import EyeDetection

class EyeFundusTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user("fundus-owner")
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def payload(self, kind="fundus", save="false"):
        b = BytesIO()
        Image.effect_noise((256, 256), 60).convert("RGB").save(b, format="PNG")
        return {"image": SimpleUploadedFile("demo.png", b.getvalue(), content_type="image/png"),
                "image_kind": kind, "save_history": save}

    def test_wrong_modality(self):
        self.assertEqual(self.client.post("/api/eye-detection/", self.payload("external"), format="multipart").status_code, 400)

    @patch("health.eye_views.infer_fundus", return_value=None)
    def test_missing_checkpoint_is_not_normal(self, infer):
        self.assertEqual(self.client.post("/api/eye-detection/", self.payload(), format="multipart").status_code, 503)
        self.assertEqual(EyeDetection.objects.count(), 0)

    @patch("health.eye_views.infer_fundus", return_value=[{"class":"Healthy","confidence":0.9}])
    def test_inconclusive_private_history(self, infer):
        result = self.client.post("/api/eye-detection/", self.payload(save="true"), format="multipart")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.data["disease"], "inconclusive")
        self.assertIsNone(result.data["confidence"])
        scan = EyeDetection.objects.get()
        self.assertFalse(scan.original_image)
        self.client.force_authenticate(User.objects.create_user("fundus-other"))
        self.assertEqual(self.client.get("/api/eye-detection/history/").data, [])
        self.assertEqual(self.client.delete(f"/api/eye-detection/{scan.pk}/").status_code, 404)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.delete(f"/api/eye-detection/{scan.pk}/").status_code, 204)

    def test_authentication_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.post("/api/eye-detection/", self.payload(), format="multipart").status_code, 401)
