import cv2
import face_recognition
import pickle
import sqlite3

DB_PATH = 'ponto.db'

def cadastrar_funcionario():
    print("📸 Iniciando câmera para cadastro...")
    video_capture = cv2.VideoCapture(0)
    
    # Configura a câmera para garantir formato correto
    video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    nome = input("Digite o nome do funcionário: ").strip()
    
    print("Olhe para a câmera. Pressione ESPAÇO para capturar ou ESC para cancelar.")
    
    while True:
        ret, frame = video_capture.read()
        if not ret:
            print("❌ Erro ao acessar a câmera")
            break
            
        # Mostra o frame original
        cv2.imshow('Cadastro - Olhe para a camera', frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == 32:  # ESPAÇO - captura
            # Converte para RGB (face_recognition usa RGB, OpenCV usa BGR)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Detecta faces
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            if len(face_encodings) == 0:
                print("❌ Nenhum rosto detectado. Tente novamente.")
                continue
            elif len(face_encodings) > 1:
                print("❌ Múltiplos rostos detectados. Apenas você deve aparecer.")
                continue
            
            # Salva o encoding no banco
            encoding_bytes = pickle.dumps(face_encodings[0])
            
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            try:
                cursor.execute(
                    "INSERT INTO funcionarios (nome, face_encoding) VALUES (?, ?)",
                    (nome, encoding_bytes)
                )
                conn.commit()
                print(f"✅ Funcionário {nome} cadastrado com sucesso!")
            except sqlite3.IntegrityError:
                print(f"❌ Funcionário {nome} já está cadastrado!")
            finally:
                conn.close()
            
            break
            
        elif key == 27:  # ESC - cancela
            print("❌ Cadastro cancelado.")
            break
    
    video_capture.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    cadastrar_funcionario()