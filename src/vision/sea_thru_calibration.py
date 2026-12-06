"""
In-Frame Optical Calibration & Sea-Thru Style Underwater Color Restoration
Implements Innovation 3.3: Uses an in-frame reference reflectance patch to estimate
channel-wise optical attenuation gains and detect the Task 2 target balloon in unlit pool water.
"""

import cv2
import numpy as np

class SeaThruColorCalibrator:
    def __init__(self, ref_patch_roi=(10, 10, 30, 30), expected_rgb=(180, 180, 180)):
        """
        :param ref_patch_roi: (x, y, w, h) bounding box of the calibration chip in camera frame
        :param expected_rgb: True factory reflectance of the neutral gray/white matte chip
        """
        self.roi = ref_patch_roi
        self.expected = np.array(expected_rgb, dtype=float) # [R, G, B]
        self.gains = np.array([1.0, 1.0, 1.0]) # [B_gain, G_gain, R_gain]

    def calibrate_gains(self, bgr_frame):
        """Samples the in-frame chip and computes real-time absorption inversion gains."""
        x, y, w, h = self.roi
        patch = bgr_frame[y : y + h, x : x + w]
        if patch.size == 0:
            return self.gains

        # Mean observed BGR on the reference patch
        mean_bgr = np.mean(patch, axis=(0, 1)) # [B, G, R]
        
        # Expected in BGR order: [B_exp, G_exp, R_exp]
        exp_bgr = np.array([self.expected[2], self.expected[1], self.expected[0]])
        
        # Invert attenuation: Gain = Expected / Observed (with epsilon clamp)
        self.gains = exp_bgr / (mean_bgr + 1e-4)
        # Clamp maximum gain to prevent noise blowup (especially on heavily absorbed Red)
        self.gains = np.clip(self.gains, 0.5, 5.0)
        return self.gains

    def restore_and_detect_balloon(self, bgr_frame, target_color="red"):
        """
        Applies dynamic optical restoration, segments target balloon, and computes guidance error.
        """
        # 1. Calibrate gains from chip
        gains = self.calibrate_gains(bgr_frame)
        
        # 2. Color compensation via matrix scaling
        restored = np.clip(bgr_frame.astype(float) * gains, 0, 255).astype(np.uint8)
        
        # 3. CLAHE enhancement on luminance channel
        lab = cv2.cvtColor(restored, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
        l = clahe.apply(l)
        enhanced = cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)
        
        # 4. HSV Segmentation for target balloon
        hsv = cv2.cvtColor(enhanced, cv2.COLOR_BGR2HSV)
        
        if target_color == "red":
            # Red wraps around 0 and 180 in HSV
            mask1 = cv2.inRange(hsv, np.array([0, 100, 50]), np.array([12, 255, 255]))
            mask2 = cv2.inRange(hsv, np.array([168, 100, 50]), np.array([180, 255, 255]))
            mask = cv2.bitwise_or(mask1, mask2)
        elif target_color == "yellow":
            mask = cv2.inRange(hsv, np.array([20, 100, 80]), np.array([35, 255, 255]))
        else:
            mask = cv2.inRange(hsv, np.array([95, 100, 80]), np.array([130, 255, 255])) # Blue

        # Morphological filtering
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

        # 5. Find balloon contour and centroid
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        detection = {
            "detected": False,
            "center": None,
            "radius_px": 0,
            "err_x": 0.0,
            "err_y": 0.0,
            "estimated_dist_m": None
        }

        H, W, _ = bgr_frame.shape
        if contours:
            largest = max(contours, key=cv2.contourArea)
            ((cx, cy), radius) = cv2.minEnclosingCircle(largest)
            if radius > 12: # Minimum detectable balloon size
                detection["detected"] = True
                detection["center"] = (int(cx), int(cy))
                detection["radius_px"] = int(radius)
                # Normalized pixel error (-1.0 to +1.0)
                detection["err_x"] = (cx - W / 2.0) / (W / 2.0)
                detection["err_y"] = (cy - H / 2.0) / (H / 2.0)
                # Pin-hole geometry distance estimate (Balloon dia D = 0.30m, focal f = 960px)
                focal_length = 960.0
                detection["estimated_dist_m"] = (focal_length * 0.30) / (2.0 * radius)

        return enhanced, detection

if __name__ == "__main__":
    print("Testing In-Frame Sea-Thru Optical Calibration Pipeline...")
    calibrator = SeaThruColorCalibrator(ref_patch_roi=(10, 10, 30, 30), expected_rgb=(180, 180, 180))
    
    # Generate synthetic unlit/murky pool image with strong red attenuation
    test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    test_frame[:, :] = (130, 110, 30) # Heavy green/blue water backscatter
    
    # Paint calibration chip in corner (attenuated gray)
    test_frame[10:40, 10:40] = (150, 140, 60) # Observed chip with red loss
    
    # Paint red target balloon at (380, 240)
    cv2.circle(test_frame, (380, 240), 35, (40, 35, 160), -1)
    
    enhanced, det = calibrator.restore_and_detect_balloon(test_frame, target_color="red")
    
    print(f"Calculated Restoration Gains [B, G, R]: {calibrator.gains.round(2)}")
    print(f"Target Detection: {det['detected']}")
    if det["detected"]:
        print(f"  Centroid: {det['center']} | Radius: {det['radius_px']} px")
        print(f"  Pixel Error X: {det['err_x']:+.3f} | Y: {det['err_y']:+.3f}")
        print(f"  Estimated Range to Target: {det['estimated_dist_m']:.2f} meters")

