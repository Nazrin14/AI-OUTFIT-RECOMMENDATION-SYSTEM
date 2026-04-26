import cv2
import numpy as np

def detect_skin_tone(image_path):

    img = cv2.imread(image_path)
    img = cv2.resize(img, (200,200))

    # center face region approx
    region = img[70:130, 70:130]

    avg = np.mean(region)

    if avg > 180:
        return "fair"
    elif avg > 130:
        return "medium"
    else:
        return "dark"