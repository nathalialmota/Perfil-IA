import sqlite3


def criar_banco():

    conn = sqlite3.connect("perfil_ia.db")

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidatos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            perfil_principal TEXT,
            perfil_secundario TEXT,
            dominancia REAL,
            influencia REAL,
            estabilidade REAL,
            conformidade REAL,
            relatorio TEXT,
            data_avaliacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def salvar_candidato(
    nome,
    principal,
    secundario,
    percentuais,
    relatorio
):

    conn = sqlite3.connect("perfil_ia.db")

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO candidatos (
            nome,
            perfil_principal,
            perfil_secundario,
            dominancia,
            influencia,
            estabilidade,
            conformidade,
            relatorio
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        nome,
        principal,
        secundario,
        percentuais["D"],
        percentuais["I"],
        percentuais["S"],
        percentuais["C"],
        relatorio
    ))

    conn.commit()
    conn.close()


def listar_candidatos():

    conn = sqlite3.connect("perfil_ia.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            nome,
            perfil_principal,
            perfil_secundario,
            dominancia,
            influencia,
            estabilidade,
            conformidade,
            data_avaliacao
        FROM candidatos
        ORDER BY id DESC
    """)

    dados = cursor.fetchall()

    conn.close()

    return dados