import pyrealsense2 as rs
import numpy as np
import cv2
import time
import os
import re
from pupil_apriltags import Detector

def get_known_tag_ids(directory):
    """
    Scans the folder for .svg files and extracts the numeric ID.
    Example: 'AprilTag_36h11_00005.svg' -> 5
    """
    known_ids = set()
    if not os.path.exists(directory):
        print(f"Directory '{directory}' not found. Please create it and add your .svg tags.")
        os.makedirs(directory)
        return known_ids

    print(f"Scanning /{directory} for .svg tags...")
    for filename in os.listdir(directory):
        if filename.lower().endswith(".svg"):
            # Extract digits from the filename
            match = re.findall(r'\d+', filename)
            if match:
                # We take the last set of numbers in case the family name has numbers (e.g., 36h11)
                # If your files are named '5.svg', match[-1] will be 5.
                tag_id = int(match[-1])
                known_ids.add(tag_id)
    
    print(f"Authorized Tag IDs: {sorted(list(known_ids))}")
    return known_ids

def get_euler_angles(R):
    """Calculates Tait-Bryan angles (Yaw, Pitch, Roll) from Rotation Matrix."""
    sy = np.sqrt(R[0, 0] * R[0, 0] + R[1, 0] * R[1, 0])
    singular = sy < 1e-6

    if not singular:
        x = np.arctan2(R[2, 1], R[2, 2]) # Pitch
        y = np.arctan2(-R[2, 0], sy)      # Yaw
        z = np.arctan2(R[1, 0], R[0, 0]) # Roll
    else:
        x = np.arctan2(-R[1, 2], R[1, 1])
        y = np.arctan2(-R[2, 0], sy)
        z = 0

    return np.degrees(x), np.degrees(y), np.degrees(z)

def run_detection():
    # 1. Load IDs from .svg files in the folder
    known_tags = get_known_tag_ids("known_tags")

    # 2. Initialize Detector
    # Ensure families matches your .svg tags (usually tag36h11)
    at_detector = Detector(families='tag36h11', nthreads=1, quad_decimate=1.0)

    pipeline = rs.pipeline()
    config = rs.config()
    # D421: Infrared is the primary sensor
    config.enable_stream(rs.stream.infrared, 1, 1280, 720, rs.format.y8, 30)
    config.enable_stream(rs.stream.depth, 1280, 720, rs.format.z16, 30)

    try:
        profile = pipeline.start(config)
        intr = profile.get_stream(rs.stream.infrared).as_video_stream_profile().get_intrinsics()
        # camera_params format: [fx, fy, cx, cy]
        camera_params = (intr.fx, intr.fy, intr.ppx, intr.ppy)

        print("\nPipeline started. Real-time tracking active...")
        last_print_time = time.time()

        while True:
            frames = pipeline.wait_for_frames()
            ir_frame = frames.get_infrared_frame()
            if not ir_frame:
                continue

            ir_image = np.asanyarray(ir_frame.get_data())
            
            # Detect all tags in view
            # tag_size: square side length in meters (0.1 = 10cm)
            tags = at_detector.detect(ir_image, estimate_tag_pose=True, 
                                      camera_params=camera_params, tag_size=0.1)

            # Filter for tags that exist in our .svg folder
            authorized_tags = [t for t in tags if t.tag_id in known_tags]

            # 1-second interval print statement
            if time.time() - last_print_time >= 1.0:
                if not authorized_tags:
                    if tags:
                        print(f"Status: Unauthorized tag detected (ID: {tags[0].tag_id})")
                    else:
                        print("Status: No tag visible.")
                else:
                    for tag in authorized_tags:
                        p, y, r = get_euler_angles(tag.pose_R)
                        print(f"MATCH: ID {tag.tag_id:2} | P: {p:6.2f}° | Y: {y:6.2f}° | R: {r:6.2f}°")
                last_print_time = time.time()

            # Visual Display
            debug_img = cv2.cvtColor(ir_image, cv2.COLOR_GRAY2BGR)
            for tag in tags:
                is_known = tag.tag_id in known_tags
                color = (0, 255, 0) if is_known else (0, 0, 255) # Green if known, Red if unknown
                
                # Draw tag boundary
                pts = tag.corners.reshape((-1, 1, 2)).astype(np.int32)
                cv2.polylines(debug_img, [pts], True, color, 2)
                
                label = f"ID: {tag.tag_id} {'(OK)' if is_known else '(???)'}"
                cv2.putText(debug_img, label, tuple(tag.corners[0].astype(int)), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            cv2.imshow('D421 IR Tracking', debug_img)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    finally:
        pipeline.stop()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    run_detection()