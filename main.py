import cv2
import sqlite3
import time
import threading
import winsound
from datetime import datetime
from ultralytics import YOLO

# ===========================
# ALARME
# ===========================

alarme_ativo = False

def tocar_alarme():
    global alarme_ativo
    winsound.PlaySound("alerta.mp3", winsound.SND_FILENAME)
    alarme_ativo = False


# ===========================
# MODELO IA
# ===========================

modelo = YOLO("best.pt")


# ===========================
# BANCO
# ===========================

conexao = sqlite3.connect("banco/epi.db")
cursor = conexao.cursor()


# ===========================
# CÂMERA
# ===========================

camera = cv2.VideoCapture(0)


# ===========================
# CONTROLE
# ===========================

ultimo_registro = 0
intervalo = 30


# ===========================
# LOOP PRINCIPAL
# ===========================

while True:

    ret, frame = camera.read()

    if not ret:
        break

    resultados = modelo(frame)

    for resultado in resultados:

        for caixa in resultado.boxes:

            classe = int(caixa.cls[0])
            nome = modelo.names[classe]

            x1, y1, x2, y2 = map(int, caixa.xyxy[0])

            # ===========================
            # COM CAPACETE
            # ===========================

            if nome == "With Helmet":

                cor = (0, 255, 0)
                texto = "CAPACETE"

            # ===========================
            # SEM CAPACETE
            # ===========================

            elif nome == "Without Helmet":

                cor = (0, 0, 255)
                texto = "SEM CAPACETE"

                if not alarme_ativo:
                    alarme_ativo = True
                    threading.Thread(
                        target=tocar_alarme,
                        daemon=True
                    ).start()

                agora_segundos = time.time()

                if agora_segundos - ultimo_registro >= intervalo:

                    ultimo_registro = agora_segundos

                    agora = datetime.now()

                    data = agora.strftime("%d/%m/%Y")
                    hora = agora.strftime("%H:%M:%S")

                    cursor.execute(
                        "INSERT INTO eventos(data,hora,evento) VALUES(?,?,?)",
                        (data, hora, "Funcionário sem capacete")
                    )

                    conexao.commit()

                    nome_arquivo = (
                        f"infracoes/{agora.strftime('%Y%m%d_%H%M%S')}.jpg"
                    )

                    cv2.imwrite(nome_arquivo, frame)

                    print("Infração registrada")

            else:
                continue

            # ===========================
            # DESENHAR
            # ===========================

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                cor,
                2
            )

            cv2.putText(
                frame,
                texto,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                cor,
                2
            )

    cv2.imshow("Sistema Inteligente de EPIs", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


camera.release()
conexao.close()
cv2.destroyAllWindows()