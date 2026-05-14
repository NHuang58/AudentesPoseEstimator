import cv2

# The Xbox 360 Kinect often registers as index 0 or 1
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) 

if not cap.isOpened():
    print("Could not open Kinect. Check drivers/power.")
else:
    print("Kinect Connected!")
    while True:
        ret, frame = cap.read()
        cv2.imshow('Kinect Test', frame)
        if cv2.waitKey(1) == ord('q'):
            break
cap.release()