"""
D421 Connectivity Diagnostic Tool
Scans for Intel RealSense hardware and reports connection status.
"""

import pyrealsense2 as rs
import time

def scan_for_d421(timeout_seconds=20, interval=2):
    """
    Scans for connected RealSense devices for a set duration.
    """
    print(f"--- Starting D421 Hardware Scan (Timeout: {timeout_seconds}s) ---")
    
    start_time = time.time()
    ctx = rs.context()
    
    while (time.time() - start_time) < timeout_seconds:
        # Query the list of connected devices
        devices = ctx.query_devices()
        
        if len(devices) > 0:
            for dev in devices:
                name = dev.get_info(rs.camera_info.name)
                serial = dev.get_info(rs.camera_info.serial_number)
                print(f"SUCCESS: Found {name} (Serial: {serial})")
                
                # Check specifically for D421 characteristics
                if "D421" in name:
                    print("Target device D421 identified and ready.")
                else:
                    print("Warning: RealSense device found, but it may not be a D421.")
            return True
        else:
            elapsed = int(time.time() - start_time)
            print(f"[{elapsed}s] No device found. Checking USB-C connection...")
        
        time.sleep(interval)
        
    print(f"--- Timeout reached: No device detected after {timeout_seconds} seconds ---")
    return False

if __name__ == "__main__":
    found = scan_for_d421()
    
    if not found:
        print("\nTROUBLESHOOTING TIPS:")
        print("1. Ensure the USB-C cable is USB 3.1 compatible.")
        print("2. The D421 consumes 1.6W; try a different USB port.")
        print("3. Check Device Manager under 'Cameras' or 'Imaging Devices'.")