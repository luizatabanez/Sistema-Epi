from flask import Flask, render_template
import sqlite3
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

app = Flask(__name__)
from flask import send_from_directory

@app.route("/")
def dashboard():

    conexao = sqlite3.connect("banco/epi.db")
    cursor = conexao.cursor()

    # Total de eventos
    cursor.execute("SELECT COUNT(*) FROM eventos")
    total = cursor.fetchone()[0]

    # Infrações (sem capacete)
    cursor.execute("""
        SELECT COUNT(*)
        FROM eventos
        WHERE evento='Funcionário sem capacete'
    """)
    infracoes = cursor.fetchone()[0]

    # Últimos eventos
    cursor.execute("""
        SELECT *
        FROM eventos
        ORDER BY rowid DESC
        LIMIT 10
    """)
    eventos = cursor.fetchall()

    # Dados do gráfico
    cursor.execute("""
        SELECT evento, COUNT(*)
        FROM eventos
        GROUP BY evento
    """)
    dados = cursor.fetchall()

    conexao.close()

    nomes = []
    valores = []

    for d in dados:
        nomes.append(d[0])
        valores.append(d[1])

    plt.figure(figsize=(8,4))
    plt.bar(nomes, valores)
    plt.title("Eventos Registrados")
    plt.xlabel("Tipo")
    plt.ylabel("Quantidade")
    plt.tight_layout()
    plt.savefig("static/grafico.png")
    plt.close()

    imagens = len(os.listdir("infracoes"))

    return render_template(
        "dashboard.html",
        total=total,
        infracoes=infracoes,
        imagens=imagens,
        eventos=eventos
    )


@app.route("/galeria")
def galeria():

    imagens = os.listdir("infracoes")

    return render_template(
        "galeria.html",
        imagens=imagens
    )


@app.route("/infracoes/<path:nome>")
def infracoes(nome):
    return send_from_directory("infracoes", nome)


if __name__ == "__main__":
    app.run(debug=True)