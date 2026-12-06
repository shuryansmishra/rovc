"""
Underwater Computer Vision Preprocessing & Color Restoration
Restores red spectrum absorption and removes underwater haze/turbidity using CLAHE & Gray-World WB.
"""

import cv2
import numpy as np

def enhance_underwater_frame(bgr_image):
    """
    Applies white balancing and Contrast Limited Adaptive Histogram Equalization (CLAHE)
    to restore color loss and contrast in underwater footage.
    """
    if bgr_image is None or bgr_image.size == 0:
        return bgr_image

    # 1. Simplified Gray-World White Balance
    b, g, r = cv2.split(bgr_image)
    b_avg, g_avg, r_avg = np.mean(b), np.mean(g), np.mean(r)
    k = (b_avg + g_avg + r_avg) / 3.0

    b = np.clip(b * (k / (b_avg + 1e-5)), 0, 255).astype(np.uint8)
    g = np.clip(g * (k / (g_avg + 1e-5)), 0, 255).astype(np.uint8)
    r = np.clip(r * (k / (r_avg + 1e-5)), 0, 255).astype(np.uint8)
    wb_img = cv2.merge([b, g, r])

    # 2. CLAHE on LAB Luminance Channel
    lab = cv2.cvtColor(wb_img, cv2.COLOR_BGR2LAB)
    l, a, b_ch = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    cl = clahe.apply(l)
    enhanced_lab = cv2.merge([cl, a, b_ch])
    
    enhanced_bgr = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)
    return enhanced_bgr

if __name__ == "__main__":
    # Test with synthetic underwater greenish frame
    test_img = np.zeros((300, 400, 3), dtype=np.uint8)
    test_img[:, :] = (180, 140, 40) # Strong blue/green tint, low red
    
    cv2.circle(test_img, (200, 150), 40, (100, 80, 20), -1) # Target object
    enhanced = enhance_underwater_frame(test_img)
    print(f"Original Mean BGR: {test_img.mean(axis=(0,1))}")
    print(f"Enhanced Mean BGR: {enhanced.mean(axis=(0,1))}")
    print("Underwater vision pipeline initialized successfully.")

