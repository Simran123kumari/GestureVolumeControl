import cv2
import mediapipe as mp
import math
import numpy as np
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
#print("installed mp")
mp_hands = mp.solutions.hands
hands = mp_hands.Hands()
mp_draw = mp.solutions.drawing_utils

devices = AudioUtilities.GetSpeakers()

interface = devices.Activate(
    IAudioEndpointVolume._iid_,
    CLSCTX_ALL,
    None
)

volume = cast(interface, POINTER(IAudioEndpointVolume))

minVol, maxVol, _ = volume.GetVolumeRange()
cap = cv2.VideoCapture(0)
volBar = 400
volPer = 0
while True:
    success, frame = cap.read()
    if not success:
        print("could not read from webcam.")
        break
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            h, w, c = frame.shape
            for id, landmark in enumerate(hand_landmarks.landmark):
                cx = int(landmark.x*w)
                cy = int(landmark.y*h)
                if id == 4:
                     thumb = (cx, cy)
                     cv2.circle(frame, thumb, 12, (255, 0, 255), -1)
                if id == 8:
                     index = (cx, cy)
                     cv2.circle(frame, index, 12, (255, 0, 255), -1)
                if 'thumb' in locals() and 'index' in locals():
                    cv2.line(frame, thumb, index, (0, 255, 0), 3)
                    length = math.hypot(
                        index[0] - thumb[0],
                        index[1] - thumb[1]
                    )
                    #print(length)
                    vol = np.interp(length, [30, 200], [minVol, maxVol])
                    volume.SetMasterVolumeLevel(vol, None)
                    volBar = np.interp(length, [30, 200], [400, 150])
                    volPer = np.interp(length, [30, 200], [0, 100])
                print(id, cx, cy)
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
    #volBar = np.interp(length, [30, 200], [400, 150])
    #volPer = np.interp(length, [30, 200], [0, 100])

    cv2.rectangle(frame, (50,150), (85,400), (0,255,0), 3)
    cv2.rectangle(frame, (50,int(volBar)), (85,400), (0,255,0), cv2.FILLED)

    cv2.putText(frame,
            f'{int(volPer)}%',
            (40,430),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (255,0,0),
            3)
    #cv2.circle(frame, (320, 240), 20, (255, 0, 0), -1)
    #cv2.line(frame, (100, 100), (500, 300), (255, 255, 0), 3)
    cv2.imshow("Gesture Volume Control", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()