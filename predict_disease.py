"""Local, multi-crop leaf disease screening using the bundled ONNX model."""

import json
import os
from functools import lru_cache

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "crop_disease_convnext_tiny.onnx")
LABEL_PATH = os.path.join(BASE_DIR, "models", "class_indices.json")
CONFIDENCE_THRESHOLD = 0.50
IMAGE_SIZE = 224
RESIZE_SHORT_EDGE = 256
MEAN = np.asarray([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.asarray([0.229, 0.224, 0.225], dtype=np.float32)


@lru_cache(maxsize=1)
def _load_detector():
    if not os.path.isfile(MODEL_PATH) or not os.path.isfile(LABEL_PATH):
        raise RuntimeError("The disease detection model or its labels are missing.")
    with open(LABEL_PATH, encoding="utf-8") as label_file:
        class_indices = json.load(label_file)
    labels = [label for label, _ in sorted(class_indices.items(), key=lambda item: int(item[1]))]
    session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])
    input_name = session.get_inputs()[0].name
    output_name = session.get_outputs()[0].name
    if len(labels) != 38 or session.get_outputs()[0].shape[-1] != len(labels):
        raise RuntimeError("The model output and its 38 disease labels do not match.")
    return session, input_name, output_name, labels


def _center_crop(image):
    width, height = image.size
    scale = RESIZE_SHORT_EDGE / min(width, height)
    resized = image.resize((round(width * scale), round(height * scale)), Image.Resampling.BICUBIC)
    left = (resized.width - IMAGE_SIZE) // 2
    top = (resized.height - IMAGE_SIZE) // 2
    return resized.crop((left, top, left + IMAGE_SIZE, top + IMAGE_SIZE))


def _preprocess(image):
    image = ImageOps.exif_transpose(image).convert("RGB")
    views = [_center_crop(image), ImageOps.mirror(_center_crop(image)), image.resize((IMAGE_SIZE, IMAGE_SIZE), Image.Resampling.BICUBIC)]
    batch = []
    for view in views:
        pixels = np.asarray(view, dtype=np.float32) / 255.0
        pixels = (pixels - MEAN) / STD
        batch.append(np.transpose(pixels, (2, 0, 1)))
    return np.stack(batch).astype(np.float32)


def _describe_label(label):
    crop, condition = label.split("___", 1)
    crop_names = {
        "Apple": "Apple", "Blueberry": "Blueberry", "Cherry_(including_sour)": "Cherry",
        "Corn_(maize)": "Corn", "Grape": "Grape", "Orange": "Orange", "Peach": "Peach",
        "Pepper,_bell": "Bell pepper", "Potato": "Potato", "Raspberry": "Raspberry",
        "Soybean": "Soybean", "Squash": "Squash", "Strawberry": "Strawberry", "Tomato": "Tomato"
    }
    crop_name = crop_names.get(crop, crop.replace("_", " ").replace(",", "").strip())
    condition = condition.replace("_", " ").replace("  ", " ").strip()
    condition = condition.replace("Cercospora leaf spot Gray leaf spot", "Cercospora / gray leaf spot")
    condition = condition.replace("Haunglongbing", "Huanglongbing")
    condition = condition.rstrip("_").strip()
    if condition.startswith("Spider mites Two-spotted spider mite"):
        condition = "Two-spotted spider mite"
    condition = condition.replace("Cedar apple rust", "Cedar-apple rust")
    is_healthy = condition.casefold() == "healthy"
    if is_healthy:
        return crop_name, "Healthy", True
    return crop_name, condition, False


def supported_disease_classes():
    """Return the disease (non-healthy) labels represented by the model."""
    with open(LABEL_PATH, encoding="utf-8") as label_file:
        mapping = json.load(label_file)
    labels = [label for label, _ in sorted(mapping.items(), key=lambda item: int(item[1]))]
    return [
        {"crop": crop, "condition": condition}
        for crop, condition, healthy in (_describe_label(label) for label in labels)
        if not healthy
    ]


def predict_disease(image_path):
    """Return screening output; abstain when confidence or view agreement is weak."""
    session, input_name, output_name, labels = _load_detector()
    with Image.open(image_path) as image:
        if image.width < 96 or image.height < 96:
            raise ValueError("Use a sharper leaf photo at least 96 × 96 pixels.")
        logits = session.run([output_name], {input_name: _preprocess(image)})[0]

    probabilities_by_view = []
    for row in logits:
        shifted = row - np.max(row)
        exponentials = np.exp(shifted)
        probabilities_by_view.append(exponentials / exponentials.sum())
    probabilities_by_view = np.asarray(probabilities_by_view)
    probabilities = probabilities_by_view.mean(axis=0)
    order = np.argsort(probabilities)[::-1]
    best_index = int(order[0])
    confidence = float(probabilities[best_index])
    view_votes = int(np.sum(np.argmax(probabilities_by_view, axis=1) == best_index))
    crop, condition, healthy = _describe_label(labels[best_index])
    recognized = confidence >= CONFIDENCE_THRESHOLD and view_votes >= 2

    candidates = []
    for index in order[:3]:
        candidate_crop, candidate_condition, candidate_healthy = _describe_label(labels[int(index)])
        candidates.append({
            "crop": candidate_crop,
            "condition": candidate_condition,
            "healthy": candidate_healthy,
            "score": round(float(probabilities[int(index)]) * 100, 1)
        })

    return {
        "recognized": recognized,
        "status": "healthy" if recognized and healthy else "disease" if recognized else "uncertain",
        "crop": crop,
        "condition": condition,
        "label": f"{crop}: {condition}",
        "confidence": round(confidence * 100, 1),
        "view_agreement": view_votes,
        "candidates": candidates,
        "supported_class_count": len(labels)
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Screen a leaf image against supported crop-disease classes.")
    parser.add_argument("image_path", type=str)
    args = parser.parse_args()
    result = predict_disease(args.image_path)
    print(json.dumps(result, indent=2))
