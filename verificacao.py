import cv2
import time

class VideoCamera:
    def __init__(self):
        # Inicializa a câmera
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.recognizer.read("trainer.yml")

        # Labels do dataset
        self.labels = {}
        with open("labels.txt") as f:
            for line in f:
                idx, nome = line.strip().split(",")
                self.labels[int(idx)] = nome

        self.admin_detected = None
        self.LIMIAR_CONF = 50
        self.LIMIAR_MOV = 2.0
        self.TEMPO_FRAUDE = 2.0

        # Inicializa frame
        ret = False
        while not ret:
            ret, frame = self.cap.read()
        self.prev_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        self.ultimo_mov = time.time()

    def generate(self):
        while True:
            ret, frame = self.cap.read()
            if not ret:
                continue

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)

            # Detecção de movimento
            diff = cv2.absdiff(gray, self.prev_gray)
            movimento = diff.mean()
            if movimento > self.LIMIAR_MOV:
                self.ultimo_mov = time.time()
            parado = (time.time() - self.ultimo_mov) > self.TEMPO_FRAUDE
            self.prev_gray = gray.copy()

            # Nenhum admin detectado inicialmente
            self.admin_detected = None

            for (x, y, w, h) in faces:
                id_, conf = self.recognizer.predict(gray[y:y+h, x:x+w])
                reconhecido = conf < self.LIMIAR_CONF
                nome_detectado = self.labels.get(id_, "Desconhecido")

                if reconhecido and not parado and nome_detectado.lower() == "admin":
                    cor = (0, 255, 0)
                    txt = f"{nome_detectado} ({conf:.1f})"
                    self.admin_detected = nome_detectado
                elif reconhecido and parado:
                    cor = (0, 165, 255)
                    txt = "Possivel fraude"
                else:
                    cor = (0, 0, 255)
                    txt = "Desconhecido"

                cv2.rectangle(frame, (x, y), (x+w, y+h), cor, 2)
                cv2.putText(frame, txt, (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, cor, 2)

            ret, jpeg = cv2.imencode('.jpg', frame)
            frame_bytes = jpeg.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

    def release(self):
        self.cap.release()
        cv2.destroyAllWindows()
