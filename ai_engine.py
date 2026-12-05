
from ultralytics import YOLO
import numpy as np

# Load AI model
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

    # Create image with detection boxes
    annotated_image = results[0].plot()

    return (
        sorted(set(detected_objects)),
        annotated_image
    )


def generate_suggestions(objects, room_type):

    suggestions = []

    messy_objects = []

    # Furniture suggestions
    if "bed" in objects:
        suggestions.append(
            "Arrange the bed neatly and use matching bedsheets."
        )

    if "chair" in objects:
        suggestions.append(
            "Place chairs neatly and keep walking areas clear."
        )

    if "dining table" in objects:
        suggestions.append(
            "Keep the table organized and avoid unnecessary clutter."
        )

    if "couch" in objects:
        suggestions.append(
            "Arrange the sofa to create a comfortable seating area."
        )

    if "tv" in objects:
        suggestions.append(
            "Position the television for comfortable viewing."
        )

    if "book" in objects:
        suggestions.append(
            "Arrange books neatly on a suitable shelf."
        )

    # General decoration suggestions
    suggestions.append(
        f"Choose colours and decorations suitable for your {room_type}."
    )

    suggestions.append(
        "Use suitable lighting to make the room more welcoming."
    )

    suggestions.append(
        "Keep enough open space for comfortable movement."
    )

    return suggestions
