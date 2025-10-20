import cv2
import os
import numpy as np

data_dir = "dataset"
faces, ids = [], []
labels = os.listdir(data_dir)

for idx, label in enumerate(labels):
    pasta = os.path.join(data_dir, label)
    for f in os.listdir(pasta):
        img = cv2.imread(os.path.join(pasta, f), cv2.IMREAD_GRAYSCALE)
        faces.append(img)
        ids.append(idx)

ids = np.array(ids)

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.train(faces, ids)
recognizer.save("trainer.yml")

with open("labels.txt", "w") as f:
    for i, lbl in enumerate(labels):
        f.write(f"{i},{lbl}\n")

print("Modelo treinado e salvo.")
