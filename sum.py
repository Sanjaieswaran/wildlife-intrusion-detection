import os
import cv2
import numpy as np
import face_recognition

known_face_dir='known_faces'
tollerance=0.6
FRAME_THICKNESS=2
FONT_THICKNESS=2
MODEL='hog'

print('Loading known faces')

known_face_encoding=[]
known_face_name=[]

for filename in os.listdir(known_face_dir):
    if filename.lower().endswith(('.png','.jpg','.jpeg')):
        image_path=os.path.join(known_face_dir,filename)




# uesr name : sanjai48
# password : sanjai101125@

