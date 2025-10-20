import cv2
import os
import time

usuario = input("Nome do usuário: ").strip()
pasta = os.path.join("dataset", usuario)
os.makedirs(pasta, exist_ok=True)

cam = cv2.VideoCapture(0)
print("Camera aberta?", cam.isOpened())

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

count = 0
print("Pressione CTRL + C para cancelar")

ultimo_log = time.time()

numero_limite = 100

while count < numero_limite:
    ret, frame = cam.read()
    if not ret:
        print("Não conseguiu ler frame da câmera.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4)

    agora = time.time()
    if agora - ultimo_log > 2:
        print("Detectados:", len(faces))
        ultimo_log = agora

    if len(faces) == 0:
        cv2.putText(frame, "Nenhum rosto detectado", (20, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    for (x, y, w, h) in faces:
        count += 1
        rosto = gray[y:y + h, x:x + w]
        caminho = os.path.join(pasta, f"{count}.jpg")
        salvo = cv2.imwrite(caminho, rosto)

        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, f"{count}/{numero_limite}", (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        if count % 10 == 0:
            print(f"{count} imagens… última salva em {caminho}: {salvo}")

        time.sleep(0.1)

    cv2.imshow("Captura", frame)

    if cv2.waitKey(1) == 27:  
        break

print(f"{count} imagens salvas em {pasta}")
cam.release()
cv2.destroyAllWindows()
print("Programa encerrado.")