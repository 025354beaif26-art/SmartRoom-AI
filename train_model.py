import os
import tensorflow as tf
from tensorflow.keras import layers, models

# Dataset folders
train_dir = "dataset"

# Image settings
IMG_SIZE = (224, 224)
BATCH_SIZE = 4

# Load images
train_data = tf.keras.utils.image_dataset_from_directory(
    train_dir,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="binary"
)

# Build AI model
model = models.Sequential([
    layers.Rescaling(1./255, input_shape=(224, 224, 3)),
    layers.Conv2D(16, 3, activation="relu"),
    layers.MaxPooling2D(),
    layers.Conv2D(32, 3, activation="relu"),
    layers.MaxPooling2D(),
    layers.Flatten(),
    layers.Dense(64, activation="relu"),
    layers.Dense(1, activation="sigmoid")
])

# Compile model
model.compile(
    optimizer="adam",
    loss="binary_crossentropy",
    metrics=["accuracy"]
)

# Train model
model.fit(train_data, epochs=10)

# Save trained model
model.save("room_condition_model.keras")

print("Room condition model training completed!")
