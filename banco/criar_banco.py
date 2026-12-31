import sqlite3

conexao = sqlite3.connect("banco/epi.db")

cursor = conexao.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS eventos(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    data TEXT,
    hora TEXT,
    evento TEXT
)
""")

conexao.commit()
conexao.close()

print("Banco criado com sucesso!")