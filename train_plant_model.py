import os
import numpy as np
import cv2
from PIL import Image
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import random
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class PlantModelTrainer:
    def __init__(self):
        self.model = None
        self.class_names = ['Rice', 'Tomato', 'Cucumber', 'Bell Pepper', 'Lettuce', 'Spinach']
        self.image_size = (224, 224)
        self.batch_size = 32
        self.epochs = 50
        
    def create_synthetic_dataset(self, samples_per_class=1000):
        """Create synthetic plant images for training"""
        print("🌱 Creating synthetic plant dataset...")
        
        # Create directories
        os.makedirs('training_data', exist_ok=True)
        for class_name in self.class_names:
            os.makedirs(f'training_data/{class_name}', exist_ok=True)
        
        # Generate synthetic images for each class
        for class_idx, class_name in enumerate(self.class_names):
            print(f"Generating {samples_per_class} images for {class_name}...")
            
            for i in range(samples_per_class):
                # Create synthetic plant image based on class characteristics
                img = self.generate_synthetic_plant_image(class_name, class_idx)
                
                # Save image
                img_path = f'training_data/{class_name}/image_{i:04d}.jpg'
                cv2.imwrite(img_path, img)
        
        print("✅ Synthetic dataset created successfully!")
    
    def generate_synthetic_plant_image(self, plant_type, class_idx):
        """Generate synthetic plant images with realistic characteristics"""
        # Create base image
        img = np.zeros((224, 224, 3), dtype=np.uint8)
        
        # Set background (soil/ground)
        img[:, :] = [139, 69, 19]  # Brown soil color
        
        # Add some variation to background
        noise = np.random.randint(-20, 20, (224, 224, 3))
        img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        
        # Generate plant-specific features
        if plant_type == 'Rice':
            img = self.add_rice_features(img)
        elif plant_type == 'Tomato':
            img = self.add_tomato_features(img)
        elif plant_type == 'Cucumber':
            img = self.add_cucumber_features(img)
        elif plant_type == 'Bell Pepper':
            img = self.add_bell_pepper_features(img)
        elif plant_type == 'Lettuce':
            img = self.add_lettuce_features(img)
        elif plant_type == 'Spinach':
            img = self.add_spinach_features(img)
        
        # Add some realistic noise and variations
        img = self.add_realistic_variations(img)
        
        return img
    
    def add_rice_features(self, img):
        """Add rice-specific visual features"""
        # Rice plants are tall and narrow with long, pointed leaves
        height, width = img.shape[:2]
        
        # Draw multiple rice plants (typically grown in clusters)
        for _ in range(random.randint(8, 15)):
            # Plant position
            x = random.randint(20, width - 20)
            plant_height = random.randint(80, 120)
            y_start = height - 20
            
            # Draw stem (tall and thin)
            cv2.line(img, (x, y_start), (x, y_start - plant_height), (34, 139, 34), 2)
            
            # Draw leaves (long, narrow, pointed)
            for leaf in range(random.randint(4, 8)):
                leaf_length = random.randint(20, 40)
                leaf_angle = random.uniform(-30, 30)
                
                # Calculate leaf end point
                end_x = int(x + leaf_length * np.cos(np.radians(leaf_angle)))
                end_y = int(y_start - random.randint(10, plant_height - 10) + leaf_length * np.sin(np.radians(leaf_angle)))
                
                cv2.line(img, (x, y_start - random.randint(10, plant_height - 10)), 
                        (end_x, end_y), (34, 139, 34), 1)
            
            # Add rice grains (small, oval)
            for grain in range(random.randint(3, 8)):
                grain_x = x + random.randint(-5, 5)
                grain_y = y_start - plant_height + random.randint(-10, 10)
                cv2.ellipse(img, (grain_x, grain_y), (3, 6), 0, 0, 360, (255, 255, 200), -1)
        
        return img
    
    def add_tomato_features(self, img):
        """Add tomato-specific visual features"""
        height, width = img.shape[:2]
        
        # Draw tomato plants (bushy, with round fruits)
        for _ in range(random.randint(3, 6)):
            x = random.randint(30, width - 30)
            plant_height = random.randint(60, 100)
            y_start = height - 20
            
            # Draw main stem
            cv2.line(img, (x, y_start), (x, y_start - plant_height), (34, 139, 34), 3)
            
            # Draw compound leaves (serrated edges)
            for leaf in range(random.randint(6, 12)):
                leaf_size = random.randint(15, 25)
                leaf_x = x + random.randint(-20, 20)
                leaf_y = y_start - random.randint(10, plant_height - 10)
                
                # Draw compound leaf structure
                cv2.circle(img, (leaf_x, leaf_y), leaf_size, (34, 139, 34), -1)
                cv2.circle(img, (leaf_x, leaf_y), leaf_size, (0, 100, 0), 1)
            
            # Add tomato fruits (round, red)
            for fruit in range(random.randint(2, 5)):
                fruit_x = x + random.randint(-15, 15)
                fruit_y = y_start - random.randint(20, plant_height - 20)
                cv2.circle(img, (fruit_x, fruit_y), random.randint(8, 12), (0, 0, 255), -1)
                cv2.circle(img, (fruit_x, fruit_y), random.randint(8, 12), (139, 0, 0), 2)
        
        return img
    
    def add_cucumber_features(self, img):
        """Add cucumber-specific visual features"""
        height, width = img.shape[:2]
        
        # Draw cucumber plants (vining, with cylindrical fruits)
        for _ in range(random.randint(2, 4)):
            x = random.randint(40, width - 40)
            plant_height = random.randint(70, 110)
            y_start = height - 20
            
            # Draw main stem (hairy)
            cv2.line(img, (x, y_start), (x, y_start - plant_height), (34, 139, 34), 2)
            
            # Draw large, heart-shaped leaves
            for leaf in range(random.randint(4, 8)):
                leaf_size = random.randint(20, 30)
                leaf_x = x + random.randint(-25, 25)
                leaf_y = y_start - random.randint(10, plant_height - 10)
                
                # Draw heart-shaped leaf
                cv2.ellipse(img, (leaf_x, leaf_y), (leaf_size, leaf_size//2), 0, 0, 360, (34, 139, 34), -1)
                cv2.ellipse(img, (leaf_x, leaf_y), (leaf_size, leaf_size//2), 0, 0, 360, (0, 100, 0), 1)
            
            # Add cucumber fruits (cylindrical, green)
            for fruit in range(random.randint(1, 3)):
                fruit_x = x + random.randint(-20, 20)
                fruit_y = y_start - random.randint(20, plant_height - 20)
                cv2.ellipse(img, (fruit_x, fruit_y), (15, 6), 0, 0, 360, (0, 255, 0), -1)
                cv2.ellipse(img, (fruit_x, fruit_y), (15, 6), 0, 0, 360, (0, 139, 0), 2)
        
        return img
    
    def add_bell_pepper_features(self, img):
        """Add bell pepper-specific visual features"""
        height, width = img.shape[:2]
        
        # Draw bell pepper plants (compact, with bell-shaped fruits)
        for _ in range(random.randint(3, 5)):
            x = random.randint(30, width - 30)
            plant_height = random.randint(50, 80)
            y_start = height - 20
            
            # Draw main stem
            cv2.line(img, (x, y_start), (x, y_start - plant_height), (34, 139, 34), 2)
            
            # Draw oval leaves
            for leaf in range(random.randint(5, 10)):
                leaf_size = random.randint(12, 18)
                leaf_x = x + random.randint(-15, 15)
                leaf_y = y_start - random.randint(10, plant_height - 10)
                
                cv2.ellipse(img, (leaf_x, leaf_y), (leaf_size, leaf_size//2), 0, 0, 360, (34, 139, 34), -1)
                cv2.ellipse(img, (leaf_x, leaf_y), (leaf_size, leaf_size//2), 0, 0, 360, (0, 100, 0), 1)
            
            # Add bell pepper fruits (bell-shaped, various colors)
            colors = [(0, 0, 255), (0, 255, 255), (0, 255, 0), (255, 255, 0)]
            for fruit in range(random.randint(1, 4)):
                fruit_x = x + random.randint(-12, 12)
                fruit_y = y_start - random.randint(15, plant_height - 15)
                color = random.choice(colors)
                cv2.ellipse(img, (fruit_x, fruit_y), (8, 10), 0, 0, 360, color, -1)
                cv2.ellipse(img, (fruit_x, fruit_y), (8, 10), 0, 0, 360, (139, 139, 139), 2)
        
        return img
    
    def add_lettuce_features(self, img):
        """Add lettuce-specific visual features"""
        height, width = img.shape[:2]
        
        # Draw lettuce plants (low, with large soft leaves)
        for _ in range(random.randint(4, 8)):
            x = random.randint(25, width - 25)
            plant_height = random.randint(30, 50)
            y_start = height - 20
            
            # Draw short stem
            cv2.line(img, (x, y_start), (x, y_start - plant_height), (34, 139, 34), 2)
            
            # Draw large, soft leaves (various shapes)
            for leaf in range(random.randint(6, 12)):
                leaf_size = random.randint(25, 35)
                leaf_x = x + random.randint(-20, 20)
                leaf_y = y_start - random.randint(5, plant_height - 5)
                
                # Draw soft, rounded leaves
                cv2.ellipse(img, (leaf_x, leaf_y), (leaf_size, leaf_size//2), 
                           random.randint(0, 180), 0, 360, (34, 139, 34), -1)
                cv2.ellipse(img, (leaf_x, leaf_y), (leaf_size, leaf_size//2), 
                           random.randint(0, 180), 0, 360, (0, 100, 0), 1)
        
        return img
    
    def add_spinach_features(self, img):
        """Add spinach-specific visual features"""
        height, width = img.shape[:2]
        
        # Draw spinach plants (small, with oval leaves)
        for _ in range(random.randint(8, 15)):
            x = random.randint(20, width - 20)
            plant_height = random.randint(20, 40)
            y_start = height - 20
            
            # Draw short stem
            cv2.line(img, (x, y_start), (x, y_start - plant_height), (34, 139, 34), 1)
            
            # Draw small, oval leaves
            for leaf in range(random.randint(4, 8)):
                leaf_size = random.randint(8, 15)
                leaf_x = x + random.randint(-10, 10)
                leaf_y = y_start - random.randint(5, plant_height - 5)
                
                cv2.ellipse(img, (leaf_x, leaf_y), (leaf_size, leaf_size//2), 0, 0, 360, (34, 139, 34), -1)
                cv2.ellipse(img, (leaf_x, leaf_y), (leaf_size, leaf_size//2), 0, 0, 360, (0, 100, 0), 1)
        
        return img
    
    def add_realistic_variations(self, img):
        """Add realistic variations to make images more natural"""
        # Add lighting variations
        brightness = random.uniform(0.8, 1.2)
        img = np.clip(img * brightness, 0, 255).astype(np.uint8)
        
        # Add slight color variations
        color_shift = np.random.randint(-10, 10, 3)
        img = np.clip(img.astype(np.int16) + color_shift, 0, 255).astype(np.uint8)
        
        # Add slight blur for realism
        if random.random() < 0.3:
            kernel_size = random.choice([3, 5])
            img = cv2.GaussianBlur(img, (kernel_size, kernel_size), 0)
        
        # Add slight noise
        noise = np.random.randint(-5, 5, img.shape)
        img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        
        return img
    
    def load_dataset(self):
        """Load and preprocess the dataset"""
        print("📊 Loading and preprocessing dataset...")
        
        images = []
        labels = []
        
        for class_idx, class_name in enumerate(self.class_names):
            class_dir = f'training_data/{class_name}'
            if not os.path.exists(class_dir):
                print(f"Creating synthetic data for {class_name}...")
                self.create_synthetic_dataset()
                break
            
            for img_file in os.listdir(class_dir):
                if img_file.endswith(('.jpg', '.jpeg', '.png')):
                    img_path = os.path.join(class_dir, img_file)
                    img = cv2.imread(img_path)
                    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                    img = cv2.resize(img, self.image_size)
                    images.append(img)
                    labels.append(class_idx)
        
        images = np.array(images, dtype=np.float32) / 255.0
        labels = np.array(labels)
        
        print(f"✅ Dataset loaded: {len(images)} images, {len(self.class_names)} classes")
        return images, labels
    
    def create_model(self):
        """Create a CNN model for plant classification"""
        print("🧠 Creating CNN model...")
        
        model = keras.Sequential([
            # Data augmentation
            layers.RandomFlip("horizontal"),
            layers.RandomRotation(0.1),
            layers.RandomZoom(0.1),
            
            # Convolutional layers
            layers.Conv2D(32, (3, 3), activation='relu', input_shape=(*self.image_size, 3)),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            layers.Conv2D(128, (3, 3), activation='relu'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            layers.Conv2D(256, (3, 3), activation='relu'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            
            # Dense layers
            layers.Flatten(),
            layers.Dropout(0.5),
            layers.Dense(512, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            layers.Dense(256, activation='relu'),
            layers.Dropout(0.2),
            layers.Dense(len(self.class_names), activation='softmax')
        ])
        
        # Compile model
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        print("✅ Model created successfully!")
        return model
    
    def train_model(self, images, labels):
        """Train the model"""
        print("🚀 Starting model training...")
        
        # Split data
        X_train, X_val, y_train, y_val = train_test_split(
            images, labels, test_size=0.2, random_state=42, stratify=labels
        )
        
        # Create callbacks
        callbacks = [
            keras.callbacks.EarlyStopping(patience=10, restore_best_weights=True),
            keras.callbacks.ReduceLROnPlateau(factor=0.5, patience=5),
            keras.callbacks.ModelCheckpoint('best_plant_model.h5', save_best_only=True)
        ]
        
        # Train model
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=self.epochs,
            batch_size=self.batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        print("✅ Model training completed!")
        return history
    
    def evaluate_model(self, images, labels):
        """Evaluate the trained model"""
        print("📈 Evaluating model...")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            images, labels, test_size=0.2, random_state=42, stratify=labels
        )
        
        # Predictions
        predictions = self.model.predict(X_test)
        y_pred = np.argmax(predictions, axis=1)
        
        # Calculate accuracy
        accuracy = np.mean(y_pred == y_test)
        print(f"🎯 Test Accuracy: {accuracy:.4f}")
        
        # Classification report
        print("\n📊 Classification Report:")
        print(classification_report(y_test, y_pred, target_names=self.class_names))
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        plt.figure(figsize=(10, 8))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=self.class_names, yticklabels=self.class_names)
        plt.title('Confusion Matrix')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        plt.savefig('confusion_matrix.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return accuracy, y_pred, y_test
    
    def save_model(self):
        """Save the trained model"""
        print("💾 Saving model...")
        
        # Save model
        self.model.save('plant_classification_model.h5')
        
        # Save class names
        with open('class_names.json', 'w') as f:
            json.dump(self.class_names, f)
        
        print("✅ Model saved successfully!")
    
    def load_trained_model(self):
        """Load a pre-trained model"""
        if os.path.exists('plant_classification_model.h5'):
            print("📥 Loading pre-trained model...")
            self.model = keras.models.load_model('plant_classification_model.h5')
            
            with open('class_names.json', 'r') as f:
                self.class_names = json.load(f)
            
            print("✅ Pre-trained model loaded!")
            return True
        return False
    
    def predict_plant(self, image):
        """Predict plant type from image"""
        if self.model is None:
            print("❌ Model not loaded. Please train or load a model first.")
            return None, 0
        
        # Preprocess image
        if isinstance(image, np.ndarray):
            img = image.copy()
        else:
            img = np.array(image)
        
        # Resize and normalize
        img = cv2.resize(img, self.image_size)
        img = img.astype(np.float32) / 255.0
        img = np.expand_dims(img, axis=0)
        
        # Predict
        predictions = self.model.predict(img, verbose=0)
        class_idx = np.argmax(predictions[0])
        confidence = predictions[0][class_idx]
        
        plant_type = self.class_names[class_idx]
        return plant_type, confidence

def main():
    """Main training function"""
    print("🌾 Plant Classification Model Training")
    print("=" * 50)
    
    # Initialize trainer
    trainer = PlantModelTrainer()
    
    # Check if model already exists
    if trainer.load_trained_model():
        print("✅ Using existing trained model!")
    else:
        # Create synthetic dataset
        trainer.create_synthetic_dataset(samples_per_class=1000)
        
        # Load dataset
        images, labels = trainer.load_dataset()
        
        # Create model
        model = trainer.create_model()
        
        # Train model
        history = trainer.train_model(images, labels)
        
        # Evaluate model
        accuracy, y_pred, y_test = trainer.evaluate_model(images, labels)
        
        # Save model
        trainer.save_model()
        
        print(f"\n🎉 Training completed with {accuracy:.4f} accuracy!")
    
    return trainer

if __name__ == "__main__":
    trainer = main()
