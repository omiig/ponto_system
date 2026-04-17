import sqlite3
from datetime import datetime

DB_PATH = 'ponto.db'

def gerar_relatorio_diario(data=None):
    if data is None:
        data = datetime.now().strftime('%Y-%m-%d')
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT f.nome, r.tipo, r.data_hora
        FROM registros_ponto r
        JOIN funcionarios f ON r.funcionario_id = f.id
        WHERE DATE(r.data_hora) = ?
        ORDER BY f.nome, r.data_hora
    ''', (data,))
    
    registros = cursor.fetchall()
    conn.close()
    
    print(f"\n📋 RELATÓRIO DE PONTO - {data}\n")
    print("=" * 50)
    
    funcionario_atual = None
    for nome, tipo, data_hora in registros:
        if nome != funcionario_atual:
            print(f"\n👤 {nome}")
            funcionario_atual = nome
        hora = datetime.strptime(data_hora, '%Y-%m-%d %H:%M:%S').strftime('%H:%M:%S')
        print(f"   {tipo}: {hora}")
    
    if not registros:
        print("Nenhum registro encontrado para esta data.")
    
    print("\n" + "=" * 50)

def gerar_horas_trabalhadas(data=None):
    """Calcula horas trabalhadas no dia"""
    if data is None:
        data = datetime.now().strftime('%Y-%m-%d')
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT f.nome, r.tipo, r.data_hora
        FROM registros_ponto r
        JOIN funcionarios f ON r.funcionario_id = f.id
        WHERE DATE(r.data_hora) = ?
        ORDER BY f.nome, r.data_hora
    ''', (data,))
    
    registros = cursor.fetchall()
    conn.close()
    
    print(f"\n⏱️  HORAS TRABALHADAS - {data}\n")
    print("=" * 50)
    
    # Agrupa por funcionário
    jornadas = {}
    for nome, tipo, data_hora in registros:
        if nome not in jornadas:
            jornadas[nome] = {'entrada': None, 'saida': None}
        hora = datetime.strptime(data_hora, '%Y-%m-%d %H:%M:%S')
        
        if tipo == 'ENTRADA':
            jornadas[nome]['entrada'] = hora
        elif tipo == 'SAIDA':
            jornadas[nome]['saida'] = hora
    
    for nome, registros in jornadas.items():
        entrada = registros['entrada']
        saida = registros['saida']
        
        if entrada and saida:
            horas = (saida - entrada).total_seconds() / 3600
            print(f"👤 {nome}: {horas:.2f} horas")
        elif entrada:
            print(f"👤 {nome}: Entrada às {entrada.strftime('%H:%M')} - SAÍDA NÃO REGISTRADA")
        elif saida:
            print(f"👤 {nome}: SAÍDA às {saida.strftime('%H:%M')} - ENTRADA NÃO REGISTRADA")
        else:
            print(f"👤 {nome}: Nenhum registro completo")
    
    print("\n" + "=" * 50)

if __name__ == '__main__':
    print("1 - Relatório diário")
    print("2 - Horas trabalhadas")
    opcao = input("Escolha: ")
    
    if opcao == '1':
        data = input("Data (YYYY-MM-DD) ou Enter para hoje: ")
        gerar_relatorio_diario(data if data else None)
    elif opcao == '2':
        data = input("Data (YYYY-MM-DD) ou Enter para hoje: ")
        gerar_horas_trabalhadas(data if data else None)