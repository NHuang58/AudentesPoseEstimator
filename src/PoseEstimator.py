import cv2
import numpy as np

# 1. Camera Parameters (Crucial for 3D pose)
# You should eventually calibrate your specific camera.
# Format: [[fx, 0, cx], [0, fy, cy], [0, 0, 1]]
K = np.array([[800, 0, 320], 
              [0, 800, 240], 
              [0, 0, 1]], dtype=np.float32)
dist_coeffs = np.zeros(5) # Assuming no lens distortion for now

# 2. Setup AprilTag Dictionary
# In OpenCV, AprilTags are handled through the Aruco module
aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)
aruco_params = cv2.aruco.DetectorParameters()
detector = cv2.aruco.ArucoDetector(aruco_dict, aruco_params)

TAG_SIZE = 0.05 # 5cm - Change this to your tag's actual size in meters

cap = cv2.VideoCapture(0)

print("Starting detector... Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret: break

    # Detect markers
    corners, ids, rejected = detector.detectMarkers(frame)

    if ids is not None:
        # Estimate pose for each marker
        # obj_points defines the 3D coordinates of the tag corners in its own frame
        obj_points = np.array([
            [-TAG_SIZE/2,  TAG_SIZE/2, 0],
            [ TAG_SIZE/2,  TAG_SIZE/2, 0],
            [ TAG_SIZE/2, -TAG_SIZE/2, 0],
            [-TAG_SIZE/2, -TAG_SIZE/2, 0]
        ], dtype=np.float32)

        for i in range(len(ids)):
            # SolvePnP finds the rotation and translation vectors
            _, rvec, tvec = cv2.solvePnP(obj_points, corners[i], K, dist_coeffs)

            # Draw the axis for visual feedback
            cv2.drawFrameAxes(frame, K, dist_coeffs, rvec, tvec, 0.03)

            # Convert rotation vector to rotation matrix
            R, _ = cv2.Rodrigues(rvec)

            # Calculate Euler Angles (Roll, Pitch, Yaw)
            pitch = np.degrees(np.arcsin(-R[2, 0]))
            yaw = np.degrees(np.arctan2(R[1, 0], R[0, 0]))
            roll = np.degrees(np.arctan2(R[2, 1], R[2, 2]))

            # Print or send to Stewart Platform
            text = f"Pitch: {pitch:.1f} Roll: {roll:.1f}"
            cv2.putText(frame, text, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # This is your Stewart Platform input:
            # target_pose = [roll, pitch, yaw]

    cv2.imshow("Stewart Platform Pose Estimator", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()