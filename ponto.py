import cv2
import face_recognition
import pickle
import sqlite3
from datetime import datetime

DB_PATH = 'ponto.db'

def carregar_funcionarios():
    """Carrega todos os funcionários do banco"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome, face_encoding FROM funcionarios")
    rows = cursor.fetchall()
    conn.close()
    
    funcionarios = []
    for row in rows:
        funcionario_id, nome, encoding_bytes = row
        encoding = pickle.loads(encoding_bytes)
        funcionarios.append({
            'id': funcionario_id,
            'nome': nome,
            'encoding': encoding
        })
    return funcionarios

def ultimo_registro_hoje(funcionario_id):
    """Retorna o último tipo de registro do funcionário hoje (ENTRADA ou SAIDA)"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    hoje = datetime.now().strftime('%Y-%m-%d')
    cursor.execute('''
        SELECT tipo FROM registros_ponto 
        WHERE funcionario_id = ? AND DATE(data_hora) = ?
        ORDER BY data_hora DESC LIMIT 1
    ''', (funcionario_id, hoje))
    
    ultimo = cursor.fetchone()
    conn.close()
    
    if ultimo is None:
        return None
    return ultimo[0]

def determinar_tipo(ultimo_registro):
    """Lógica simples: se último foi ENTRADA, agora é SAIDA. Se None ou SAIDA, agora é ENTRADA"""
    if ultimo_registro is None:
        return 'ENTRADA'
    
    if ultimo_registro == 'ENTRADA':
        return 'SAIDA'
    
    if ultimo_registro == 'SAIDA':
        return 'ENTRADA'
    
    print(f"⚠️ Valor inesperado no banco: '{ultimo_registro}'. Usando ENTRADA como fallback.")
    return 'ENTRADA'  # Fallback seguro

def registrar_ponto(funcionario_id, nome, tipo):

    # VALIDAÇÃO ANTES DE INSERIR
    if tipo not in ['ENTRADA', 'SAIDA']:
        print(f"❌ ERRO: Tipo '{tipo}' é inválido para {nome}!")
        print(f"   Apenas 'ENTRADA' ou 'SAIDA' são permitidos.")
        print(f"   Registro ignorado.")
        return False
    print(f"🔍 DEBUG: Tentando inserir tipo='{tipo}' para {nome}") 

    """Registra o ponto no banco"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO registros_ponto (funcionario_id, tipo)
        VALUES (?, ?)
    ''', (funcionario_id, tipo))
    conn.commit()
    conn.close()
    
    hora_atual = datetime.now().strftime('%H:%M:%S')
    print(f"✅ {nome} - {tipo} registrada às {hora_atual}")
    return f"{nome} - {tipo} registrada"

def main():
    print("🎥 Iniciando sistema de ponto facial (Entrada/Saída)...")
    print("Pressione 'q' para sair")
    
    funcionarios = carregar_funcionarios()
    if not funcionarios:
        print("⚠️ Nenhum funcionário cadastrado! Execute cadastrar.py primeiro.")
        return
    
    known_encodings = [f['encoding'] for f in funcionarios]
    known_names = [f['nome'] for f in funcionarios]
    known_ids = [f['id'] for f in funcionarios]
    
    video_capture = cv2.VideoCapture(0)
    
    # Configurações da câmera
    video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    # Cache para evitar múltiplos registros no mesmo frame
    ultimo_registro_tempo = {}
    
    while True:
        ret, frame = video_capture.read()
        if not ret:
            print("❌ Erro ao acessar a câmera")
            break
        
        # Converte para RGB (face_recognition usa RGB)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Reduz tamanho para processamento mais rápido (opcional)
        small_frame = cv2.resize(rgb_frame, (0, 0), fx=0.5, fy=0.5)
        
        face_locations = face_recognition.face_locations(small_frame)
        face_encodings = face_recognition.face_encodings(small_frame, face_locations)
        
        for face_location, face_encoding in zip(face_locations, face_encodings):
            matches = face_recognition.compare_faces(known_encodings, face_encoding)
            name = "Desconhecido"
            funcionario_id = None
            
            if True in matches:
                match_index = matches.index(True)
                name = known_names[match_index]
                funcionario_id = known_ids[match_index]
                
                # Evita múltiplos registros em sequência rápida
                agora = datetime.now()
                if funcionario_id in ultimo_registro_tempo:
                    diff = (agora - ultimo_registro_tempo[funcionario_id]).total_seconds()
                    if diff < 3:
                        continue
                
                # Determina o tipo (ENTRADA ou SAIDA)
                ultimo = ultimo_registro_hoje(funcionario_id)
                tipo = determinar_tipo(ultimo)
                
                # Registra o ponto
                registrar_ponto(funcionario_id, name, tipo)
                ultimo_registro_tempo[funcionario_id] = agora
            
            # Desenha o retângulo (ajustando para o tamanho original)
            top, right, bottom, left = face_location
            top *= 2
            right *= 2
            bottom *= 2
            left *= 2
            
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), (0, 255, 0), cv2.FILLED)
            cv2.putText(frame, name, (left + 6, bottom - 6), 
                       cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 1)
        
        cv2.imshow('Ponto Facial - Entrada/Saida', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    video_capture.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()