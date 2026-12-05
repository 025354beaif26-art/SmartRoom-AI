
from ultralytics import YOLO
import numpy as np

model = YOLO("yolov8n.pt")


def detect_objects(image):

    image_array = np.array(image)
    results = model(image_array)

    detected_objects = []
    detected_items = []

    for result in results:
        for box in result.boxes:

            class_id = int(box.cls[0])
            object_name = model.names[class_id]
            confidence = float(box.conf[0])

            detected_objects.append(object_name)

            detected_items.append({
                "name": object_name,
                "confidence": round(confidence * 100, 1)
            })

    annotated_image = results[0].plot()

    return (
        sorted(set(detected_objects)),
        annotated_image,
        detected_items
    )


def analyze_room(objects, room_type):

    organization_tips = []
    decoration_tips = []

    # Organization suggestions
    if "book" in objects:
        organization_tips.append(
            "Arrange books neatly on a bookshelf."
        )

    if "chair" in objects:
        organization_tips.append(
            "Keep chairs properly arranged and walking areas clear."
        )

    if "bed" in objects:
        organization_tips.append(
            "Arrange pillows and bedsheets neatly."
        )

    if "bottle" in objects:
        organization_tips.append(
            "Keep bottles together in a suitable storage area."
        )

    if "cup" in objects:
        organization_tips.append(
            "Keep cups in their designated storage space."
        )

    # Decoration suggestions
    decoration_tips.append(
        f"Choose a colour theme suitable for your {room_type}."
    )

    decoration_tips.append(
        "Use suitable lighting to create a welcoming atmosphere."
    )

    decoration_tips.append(
        "Arrange furniture to maintain comfortable walking space."
    )

    return organization_tips, decoration_tips

