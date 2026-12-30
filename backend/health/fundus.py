"""Local experimental classifier for the supplied DenseNet121 checkpoint."""
import json
import math
import os
import logging
from functools import lru_cache
from pathlib import Path

logger = logging.getLogger(__name__)
MODEL_DIR = Path(__file__).resolve().parents[1] / "models"

def model_paths():
    return (Path(os.environ.get("EYE_MODEL_PATH") or MODEL_DIR / "best_model.pth"),
            Path(os.environ.get("EYE_MODEL_METADATA") or MODEL_DIR / "metadata.json"))

@lru_cache(maxsize=2)
def load_fundus(weights, metadata, device="cpu"):
    import torch
    from torchvision.models import densenet121

    config = json.loads(Path(metadata).read_text(encoding="utf-8"))
    labels = config["classes"]
    size = config["image_size"]
    mean, std = config["mean"], config["std"]
    if (not isinstance(labels, list) or len(labels) < 2 or
        any(not isinstance(x, str) or not x.strip() for x in labels) or len(set(labels)) != len(labels)):
        raise ValueError("Supply exact ordered training labels")
    if (not isinstance(size, int) or not 128 <= size <= 1024 or len(mean) != 3 or
        len(std) != 3 or any(not math.isfinite(float(x)) for x in mean + std) or
        any(float(x) <= 0 for x in std)):
        raise ValueError("Invalid training image size or normalization")
    payload = torch.load(weights, map_location="cpu", weights_only=True)
    if (not isinstance(payload, dict) or payload.get("architecture") != "densenet121" or
        payload.get("classes") != labels or payload.get("preprocessing") != "square_pad_224" or size != 224):
        raise ValueError("Checkpoint and metadata disagree")
    model = densenet121(weights=None)
    # The actual checkpoint stores classifier.1 weights. Dropout is inactive during evaluation.
    model.classifier = torch.nn.Sequential(torch.nn.Identity(),
                                           torch.nn.Linear(model.classifier.in_features, len(labels)))
    model.load_state_dict(payload["model"], strict=True)
    return model.to(device).eval(), config

def prepare_image(image, config):
    from PIL import ImageOps
    from torchvision.transforms import Compose, Resize, ToTensor, Normalize
    size = config["image_size"]
    # The checkpoint records square_pad_224. Padding color and normalization
    # are provisional because the original training script was not supplied.
    side = max(image.size)
    image = ImageOps.pad(image.convert("RGB"), (side, side), color="black")
    return Compose([Resize((size, size)), ToTensor(),
                    Normalize(config["mean"], config["std"])])(image).unsqueeze(0)

def infer_fundus(image):
    weights, metadata = model_paths()
    if not weights.is_file() or not metadata.is_file():
        return None
    import torch
    requested = os.environ.get("EYE_DEVICE", "auto").lower()
    if requested not in ("cpu", "cuda", "auto"):
        raise ValueError("EYE_DEVICE must be cpu, cuda or auto")
    cuda = requested != "cpu" and torch.cuda.is_available()
    def execute(device):
        model, config = load_fundus(str(weights), str(metadata), device)
        with torch.inference_mode():
            scores = torch.softmax(model(prepare_image(image, config).to(device)), dim=1)[0].cpu().tolist()
        if not all(math.isfinite(x) for x in scores):
            raise RuntimeError("Nonfinite model output")
        return sorted([{"class": label, "confidence": float(score), "box": None}
                       for label, score in zip(config["classes"], scores)],
                      key=lambda x: x["confidence"], reverse=True)
    if cuda:
        try:
            return execute("cuda")
        except RuntimeError:
            logger.warning("CUDA model inference failed, retrying on CPU")
            load_fundus.cache_clear()
            torch.cuda.empty_cache()
    return execute("cpu")
