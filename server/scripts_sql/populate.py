import os
import psycopg2

def executar_sql_arquivo(cursor, caminho_arquivo):
    with open(caminho_arquivo, 'r', encoding='utf-8') as f:
        sql = f.read()
    cursor.execute(sql)

def main():
    conn = psycopg2.connect(
        host="localhost",
        dbname="smartpark",
        user="postgres",
        password="admin",
        port=5432
    )

    try:
        cursor = conn.cursor()

        # Diretório onde está o script populate.py
        pasta_scripts = os.path.dirname(os.path.abspath(__file__))

        arquivos_populate = [
            'usuario.sql',
            'funcionario.sql',
            'veiculo.sql',
            'vaga.sql',
        ]

        for arquivo in arquivos_populate:
            caminho = os.path.join(pasta_scripts, arquivo)
            print(f"Executando {arquivo}...")
            executar_sql_arquivo(cursor, caminho)

        conn.commit()
        print("População concluída com sucesso!")

    except Exception as e:
        conn.rollback()
        print("Erro ao popular o banco:", e)
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    main()
