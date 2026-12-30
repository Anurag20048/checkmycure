"""Experimental fundus screening, isolated from other healthcare routes."""
import logging
import threading
from io import BytesIO
from PIL import Image, ImageStat
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import UserRateThrottle
from rest_framework.response import Response
from .models import EyeDetection
from .fundus import infer_fundus

logger = logging.getLogger(__name__)
lock = threading.Lock()
LIMIT = 8 * 1024 * 1024
NOTE = "Experimental model scores only. This cannot confirm or exclude disease. Training normalization and clinical performance have not been independently verified."

class EyeThrottle(UserRateThrottle):
    rate = "10/min"

@api_view(["POST"])
@permission_classes([IsAuthenticated])
@throttle_classes([EyeThrottle])
def detect_eye_disease(request):
    if request.data.get("image_kind") != "fundus":
        return Response({"error": "A retinal fundus photograph is required; an ordinary eye or webcam photo is not supported."}, status=400)
    uploaded = request.FILES.get("image")
    if not uploaded:
        return Response({"error": "Upload a JPEG, PNG or WebP fundus image."}, status=400)
    if uploaded.size > LIMIT:
        return Response({"error": "Maximum upload size is 8 MB."}, status=413)
    try:
        with Image.open(BytesIO(uploaded.read(LIMIT + 1))) as source:
            if source.format not in ("JPEG", "PNG", "WEBP") or min(source.size) < 128 or source.width * source.height > 16000000:
                return Response({"error": "Unsupported image format or dimensions."}, status=400)
            image = source.convert("RGB")
        if max(ImageStat.Stat(image).stddev) < 3:
            return Response({"error": "Image has insufficient visual detail."}, status=400)
    except (ValueError, OSError, Image.DecompressionBombError):
        return Response({"error": "Invalid image."}, status=400)
    try:
        with lock:
            scores = infer_fundus(image)
        if not scores:
            return Response({"error": "DenseNet121 checkpoint is missing. See backend/models/README.md."}, status=503)
    except Exception:
        logger.exception("Fundus inference failed")
        return Response({"error": "Model inference failed; no screening result was generated."}, status=503)
    scan_id = None
    if str(request.data.get("save_history", "")).lower() in ("true", "1"):
        scan_id = EyeDetection.objects.create(
            user=request.user, disease="inconclusive", confidence=None,
            detections={"results": scores, "model_kind": "densenet121"},
            recommendations=NOTE,
        ).pk
    response = Response({"success": True, "detection_id": scan_id, "disease": "inconclusive",
                         "confidence": None, "severity": "unverified", "detections": scores,
                         "recommendations": NOTE, "model_kind": "densenet121", "clinical_validation": False})
    response["Cache-Control"] = "no-store"
    return response

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_eye_detection_history(request):
    records = []
    for scan in EyeDetection.objects.filter(user=request.user)[:100]:
        info = scan.detections if isinstance(scan.detections, dict) else {}
        current = info.get("model_kind") == "densenet121"
        records.append({"id": scan.pk, "disease": "inconclusive" if current else "Legacy unverified scan",
                        "confidence": None, "created_at": scan.created_at,
                        "detections": info.get("results", []) if current else []})
    response = Response(records)
    response["Cache-Control"] = "no-store"
    return response

@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def delete_eye_scan(request, pk):
    scan = EyeDetection.objects.filter(pk=pk, user=request.user).first()
    if scan is None:
        return Response({"error": "Not found."}, status=404)
    scan.original_image.delete(save=False)
    scan.processed_image.delete(save=False)
    scan.delete()
    return Response(status=204)
