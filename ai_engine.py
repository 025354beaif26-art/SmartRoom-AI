
from ultralytics import YOLO
import numpy as np

# Load the YOLO AI model
model = YOLO("yolov8n.pt")


def detect_objects(image):

    image_array = np.array(image)

    results = model(image_array)

    detected_objects = []

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0])
            object_name = model.names[class_id]

            detected_objects.append(object_name)

    return sorted(set(detected_objects))


def generate_suggestions(objects):

    suggestions = []

    if "bed" in objects:
        suggestions.append(
            "Keep the bed in a position that allows easy movement."
        )

    if "chair" in objects:
        suggestions.append(
            "Arrange chairs neatly and keep walking areas clear."
        )

    if "dining table" in objects or "table" in objects:
        suggestions.append(
            "Keep tables organized and avoid unnecessary clutter."
        )

    if "sofa" in objects:
        suggestions.append(
            "Arrange seating to create a comfortable space."
        )

    if "tv" in objects:
        suggestions.append(
            "Place the television where it can be viewed comfortably."
        )

    if not suggestions:
        suggestions.append(
            "Try adding suitable furniture and organizing the available space."
        )

    suggestions.append(
        "Choose matching colours and suitable lighting for your room."
    )

    return suggestions
