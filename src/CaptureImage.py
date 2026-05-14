import pyrealsense2 as rs
import numpy as np
import cv2
import os

def capture_and_save():
    # 1. Create a directory for images if it doesn't exist
    save_path = "images"
    if not os.path.exists(save_path):
        os.makedirs(save_path)

    # 2. Configure the D421 streams
    pipeline = rs.pipeline()
    config = rs.config()
    
    # D421 specific: Use Infrared since there is no RGB sensor
    config.enable_stream(rs.stream.infrared, 1, 1280, 720, rs.format.y8, 30)
    config.enable_stream(rs.stream.depth, 1280, 720, rs.format.z16, 30)

    try:
        # 3. Start the pipeline
        pipeline.start(config)
        print("Waiting for frames...")

        # Skip first few frames for auto-exposure to stabilize
        for i in range(10):
            pipeline.wait_for_frames()

        # 4. Capture a coherent set of frames
        frames = pipeline.wait_for_frames()
        ir_frame = frames.get_infrared_frame()
        depth_frame = frames.get_depth_frame()

        if not ir_frame or not depth_frame:
            print("Failed to capture frames.")
            return

        # 5. Convert frames to numpy arrays
        ir_image = np.asanyarray(ir_frame.get_data())
        
        # Apply colormap to depth for a visual representation
        depth_image = np.asanyarray(depth_frame.get_data())
        depth_colormap = cv2.applyColorMap(cv2.convertScaleAbs(depth_image, alpha=0.03), cv2.COLORMAP_JET)

        # 6. Save the images
        ir_filename = os.path.join(save_path, "capture_ir.png")
        depth_filename = os.path.join(save_path, "capture_depth.png")
        
        cv2.imwrite(ir_filename, ir_image)
        cv2.imwrite(depth_filename, depth_colormap)

        print(f"Images saved successfully in /{save_path}")
        
        # 7. Display the captured images
        cv2.imshow('Captured IR', ir_image)
        cv2.imshow('Captured Depth', depth_colormap)

    finally:
        pipeline.stop()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    capture_and_save()