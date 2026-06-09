import cv2
import time
import numpy as np
from cvzone.HandTrackingModule import HandDetector
filters=[
    "Greyscale"
    "Sepia"
    "Negative"
    "Blur"
]
current_filter=0
last_action_time=0
devounce_time=0
capture=cv2.VideoCapture(0)
if not capture.isOpened:
    print("Error, could not access webcam")
    exit()
detector=HandDetector(detectionCon=0.7,maxHands=2)
def Apply_Filter(frame,filter_type):
    if filter_type=="Grayscale":
        return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    if filter_type=="Sepia":
        sepia_filter=np.array([[0.272, 0.534, 0.131]
                               [0.349, 0.686, 0.168]
                                [0.393, 0.769, 0.186]])
        sepia_frame=cv2.transform(frame, sepia_filter)
        sepia_frame=np.clip(sepia_frame,0,255)
        return sepia_frame.astype(np.uint8)
    if filter_type=="Negative":
        return cv2.bitwise_not(frame)
    if filter_type=="Blur":
        return cv2.GaussianBlur(frame,(15,15),0)
    return frame
while True:
    success,image=capture.read()
    if not success:
        print("Failed to read the frame from webcam")
        break
    image.flip(image,1)
    hands,image=detector.findHands(image)
    if hands:
        hand=hands[0]
        lmlist=hand["lmlist"]
        thumbx,thumby=lmlist[4][0:2]
        indexx,indexy=lmlist[8][0:2]
        middlex,middley=[12][0:2]
        cv2.circle(image,(thumbx,thumby),10,(255,0,0),cv2.FILLED)
        cv2.circle(image,(indexx,indexy),10,(0,255,0),cv2.FILLED)
        cv2.circle(image,(middlex,middley),10,(0,0,255),cv2.FILLED)
        current_time=time.time()
        if abs(thumbx-indexx)<30 and abs(thumby-indexy)<30:
            if current_time-last_action_time>devounce_time:
                cv2.putText(image,"Pucture captured",(50,50),cv2.FONT_HERSHEY_COMPLEX,1,(0,255,0),2)
                last_action_time=current_time
                filename=f"picture_{int(time.time())}.jpg"
                cv2.imrite(filename,image)
        elif abs(thumbx-middlex)<30 and abs(thumby-middley)<30:
            if current_time-last_action_time>devounce_time:
                current_filter=(current_filter + 1)%len(filters)
                last_action_time=current_time
                print(f"Filter changed to {filters[current_filter]}")
    filtered_image=Apply_Filter(image,filters[current_filter])
    if filters[current_filter]=="Grayscale":
        cv2.imshow("Gesture-controlled photo app",
                   cv2.cvtColor(filtered_image, cv2.COLOR_GRAY2BGR))
    else:
        cv2.imshow("Gesture-controlled photo app",filtered_image)
    if cv2.waitKey(1)&0xFF==ord("q"):
        break
capture.release()
cv2.destroyAllWindows()