import os
import cv2
import mediapipe as mp
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import joblib

mp_pose = mp.solutions.pose

def extract_features(image_path):
    img = cv2.imread(image_path)

    if img is None:
        return None

    h, w = img.shape[:2]
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    with mp_pose.Pose(static_image_mode=True) as pose:
        results = pose.process(img_rgb)

        if not results.pose_landmarks:
            return None

        lm = results.pose_landmarks.landmark

        def dist(p1, p2):
            return np.sqrt(((p1.x - p2.x)*w)**2 + ((p1.y - p2.y)*h)**2)

        shoulder = dist(lm[11], lm[12])
        hip = dist(lm[23], lm[24])

        shoulder_mid_y = (lm[11].y + lm[12].y)/2
        hip_mid_y = (lm[23].y + lm[24].y)/2
        torso = abs(shoulder_mid_y - hip_mid_y)*h

        ankle_y = (lm[27].y + lm[28].y)/2
        height = abs(lm[0].y - ankle_y)*h

        return [
            shoulder/(hip+1e-5),
            shoulder/(height+1e-5),
            hip/(height+1e-5),
            torso/(height+1e-5)
        ]


def train_model(gender):
    path = f"dataset/{gender}"

    X, y = [], []

    for label_name in ["small", "medium", "large"]:
        folder = os.path.join(path, label_name)

        for file in os.listdir(folder):
            img_path = os.path.join(folder, file)

            feats = extract_features(img_path)

            if feats is None:
                continue

            label = {"small":0, "medium":1, "large":2}[label_name]

            X.append(feats)
            y.append(label)

    model = RandomForestClassifier(n_estimators=200)
    model.fit(X, y)

    joblib.dump(model, f"{gender}_size_model.pkl")

    print(f"{gender} model trained")


train_model("male")
train_model("female")