
from ultralytics import YOLO
import numpy as np
import os
import tensorflow as tf

# YOLO Object Detection Model
model = YOLO("yolov8n.pt")


# Object Detection
def detect_objects(image):

    image_array = np.array(image.convert("RGB"))

    results = model(
        image_array,
        conf=0.40
    )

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


# Room Analysis and Suggestions
def analyze_room(objects, room_type):

    organization_tips = []
    decoration_tips = []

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

    if "couch" in objects:
        organization_tips.append(
            "Arrange cushions neatly on the couch."
        )

    if "dining table" in objects:
        organization_tips.append(
            "Keep the dining table clean and organized."
        )

    if "tv" in objects:
        organization_tips.append(
            "Keep the TV area tidy and cables organized."
        )

    decoration_tips.append(
        f"Choose a colour theme suitable for your {room_type}."
    )

    decoration_tips.append(
        "Use suitable lighting to create a welcoming atmosphere."
    )

    decoration_tips.append(
        "Arrange furniture to maintain comfortable walking space."
    )

    decoration_tips.append(
        "Add suitable decorative items to improve the room's appearance."
    )

    return organization_tips, decoration_tips


# Clean and Messy Room Detection
condition_model = None


def predict_room_condition(image):

    global condition_model

    if condition_model is None:

        model_path = os.path.join(
            os.path.dirname(__file__),
            "room_condition_model.keras"
        )

        condition_model = tf.keras.models.load_model(
            model_path
        )

    image = image.convert("RGB")
    image = image.resize((224, 224))

    image_array = np.array(image).astype("float32")

    image_array = tf.keras.applications.mobilenet_v2.preprocess_input(
        image_array
    )

    image_array = np.expand_dims(image_array, axis=0)

    prediction = float(
        condition_model.predict(
            image_array,
            verbose=0
        )[0][0]
    )

    if not np.isfinite(prediction):
        return "Uncertain", 0.0

    prediction = max(0.0, min(1.0, prediction))

    if prediction >= 0.60:
        return "Messy", round(prediction * 100, 1)

    elif prediction <= 0.40:
        return "Clean", round((1 - prediction) * 100, 1)

    else:
        confidence = max(prediction, 1 - prediction)
        return "Uncertain", round(confidence * 100, 1)

