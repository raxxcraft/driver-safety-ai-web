import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.models import Model
import os

# Check if paths exist
train_dir = "dataset/train"
val_dir = "dataset/val"

if not os.path.exists(train_dir) or not os.path.exists(val_dir):
    print(f"Error: dataset directories not found.")
    exit()

# Data Augmentation for better generalization
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    fill_mode='nearest'
)

val_datagen = ImageDataGenerator(rescale=1./255)

train = train_datagen.flow_from_directory(
    train_dir,
    target_size=(224,224),
    batch_size=32,
    class_mode='categorical'
)

val = val_datagen.flow_from_directory(
    val_dir,
    target_size=(224,224),
    batch_size=32,
    class_mode='categorical'
)

# Use MobileNetV2 as base model
base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(224, 224, 3))
base_model.trainable = False  # Freeze base layers

x = base_model.output
x = GlobalAveragePooling2D()(x)
x = Dense(512, activation='relu')(x)
x = Dropout(0.5)(x)
predictions = Dense(4, activation='softmax')(x)

model = Model(inputs=base_model.input, outputs=predictions)

model.compile(optimizer='adam',
              loss='categorical_crossentropy',
              metrics=['accuracy'])

print("Starting Transfer Learning for 15 epochs...")
model.fit(train, validation_data=val, epochs=15)

# Fine-tune the last few layers
print("Fine-tuning base model...")
base_model.trainable = True
# Freeze early layers, keep last 20 layers trainable
for layer in base_model.layers[:-20]:
    layer.trainable = False

model.compile(optimizer=tf.keras.optimizers.Adam(1e-5), # Lower learning rate
              loss='categorical_crossentropy',
              metrics=['accuracy'])

model.fit(train, validation_data=val, epochs=5)

if not os.path.exists("models"):
    os.makedirs("models")

model.save("models/custom_model.h5")
print("High-accuracy model saved to models/custom_model.h5")
