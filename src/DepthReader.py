"""
D421 Depth Telemetry Tool
Streams and prints real-time depth data and sensor metadata.
"""

import pyrealsense2 as rs
import numpy as np
import time

def get_depth_telemetry():
    # Initialize pipeline and config for D421
    pipeline = rs.pipeline()
    config = rs.config()

    # The D421 depth stream supports Z [16 bits] format [cite: 44]
    # Resolution 640x480 is a standard stable choice for telemetry [cite: 44, 58]
    config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)

    try:
        # Start streaming
        profile = pipeline.start(config)
        
        # Get depth scale (distance in meters for each unit in the Z-frame)
        depth_sensor = profile.get_device().first_depth_sensor()
        depth_scale = depth_sensor.get_depth_scale()
        
        print(f"--- D421 Telemetry Active ---")
        print(f"Depth Scale: {depth_scale} meters per unit")
        print(f"Recommended Range: 0.2m to >2m [cite: 13]")
        print("Press Ctrl+C to stop.\n")

        while True:
            # Wait for a coherent set of frames
            frames = pipeline.wait_for_frames()
            depth_frame = frames.get_depth_frame()

            if not depth_frame:
                continue

            # Calculate center point depth
            width = depth_frame.get_width()
            height = depth_frame.get_height()
            
            # The depth origin is the center of the left imager 
            # We sample the center of the FOV (75H x 50V) [cite: 13, 58]
            dist_to_center = depth_frame.get_distance(width // 2, height // 2)

            # Metadata and Power Telemetry
            # D421 typical power is 1.6W [cite: 24, 30]
            print(f"[{time.strftime('%H:%M:%S')}] "
                  f"Center Depth: {dist_to_center:.3f}m | "
                  f"Resolution: {width}x{height} | "
                  f"Frame #: {depth_frame.get_frame_number()}")

            time.sleep(1)

    except Exception as e:
        print(f"Error: {e}")
    finally:
        pipeline.stop()

if __name__ == "__main__":
    get_depth_telemetry()