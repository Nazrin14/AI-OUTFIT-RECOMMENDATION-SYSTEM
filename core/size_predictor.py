import joblib
import numpy as np
from PIL import Image

male_model = joblib.load("male_size_model.pkl")
female_model = joblib.load("female_size_model.pkl")
from deepface import DeepFace
import cv2

def detect_gender(image_path):
    try:
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 🔥 Load face detector
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        # ❌ No face found
        if len(faces) == 0:
            print("No face detected → fallback")
            return "male"

        # ✅ Take first face
        (x, y, w, h) = faces[0]

        face_img = img[y:y+h, x:x+w]

        # Save temp face
        temp_path = "temp_face.jpg"
        cv2.imwrite(temp_path, face_img)

        # 🔥 DeepFace on FACE only
        result = DeepFace.analyze(
            img_path=temp_path,
            actions=['gender'],
            enforce_detection=False
        )

        gender = result[0]['dominant_gender']

        print("Detected Gender:", gender)

        return "male" if gender.lower() == "man" else "female"

    except Exception as e:
        print("Gender detection error:", e)
        return "male"  # fallback
import cv2
import mediapipe as mp
import numpy as np

mp_pose = mp.solutions.pose

def extract_features(image_path):
    img = cv2.imread(image_path)

    if img is None:
        return None  # Return None instead of zeros

    h, w = img.shape[:2]  # Get image dimensions
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    with mp_pose.Pose(static_image_mode=True, min_detection_confidence=0.5) as pose:
        results = pose.process(img_rgb)

        if not results.pose_landmarks:
            print("No body detected")
            return None

        landmarks = results.pose_landmarks.landmark

        # Key landmarks
        left_shoulder = landmarks[11]
        right_shoulder = landmarks[12]
        left_hip = landmarks[23]
        right_hip = landmarks[24]
        left_ankle = landmarks[27]
        right_ankle = landmarks[28]
        nose = landmarks[0]

        # Check visibility - reject low-confidence detections
        min_visibility = 0.5
        key_points = [left_shoulder, right_shoulder, left_hip, right_hip]
        if any(p.visibility < min_visibility for p in key_points):
            print("Key body parts not clearly visible")
            return None

        # Calculate PIXEL distances (scale-aware)
        def pixel_distance(p1, p2):
            dx = (p1.x - p2.x) * w
            dy = (p1.y - p2.y) * h
            return np.sqrt(dx**2 + dy**2)

        shoulder_width = pixel_distance(left_shoulder, right_shoulder)
        hip_width = pixel_distance(left_hip, right_hip)
        
        # Torso length (shoulder midpoint to hip midpoint)
        shoulder_mid_y = (left_shoulder.y + right_shoulder.y) / 2
        hip_mid_y = (left_hip.y + right_hip.y) / 2
        torso_length = abs(shoulder_mid_y - hip_mid_y) * h

        # Body height estimate (nose to ankles)
        ankle_y = (left_ankle.y + right_ankle.y) / 2
        body_height = abs(nose.y - ankle_y) * h

        # RATIOS (scale-independent features)
        shoulder_to_hip_ratio = shoulder_width / (hip_width + 1e-5)
        shoulder_to_height_ratio = shoulder_width / (body_height + 1e-5)
        hip_to_height_ratio = hip_width / (body_height + 1e-5)
        torso_to_height_ratio = torso_length / (body_height + 1e-5)

        features = [
            shoulder_to_hip_ratio,
            shoulder_to_height_ratio,
            hip_to_height_ratio,
            torso_to_height_ratio
        ]

        print(f"Shoulder/Hip Ratio: {shoulder_to_hip_ratio:.3f}")
        print(f"Shoulder/Height Ratio: {shoulder_to_height_ratio:.3f}")
        print(f"Hip/Height Ratio: {hip_to_height_ratio:.3f}")
        print(f"Torso/Height Ratio: {torso_to_height_ratio:.3f}")

        return features


def predict_size(image_path, gender):
    features = extract_features(image_path)

    # Handle detection failure
    if features is None:
        return "M", 50.0  # Default fallback with low confidence

    model = male_model if gender == "male" else female_model

    pred = model.predict([features])[0]
    prob = model.predict_proba([features])[0]
    confidence = max(prob)

    size = ["S", "M", "L"][pred]

    print(f"Features: {features}")
    print(f"Prediction: {size}, Confidence: {confidence:.2%}")

    return size, round(confidence * 100, 2)
