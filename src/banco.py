
import math
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


CAMINHO_BANCO = Path(__file__).resolve().parent / "temperatura.db"


def conectar():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_banco():
    conexao = conectar()

    try:
        with conexao:
            conexao.execute("""
                CREATE TABLE IF NOT EXISTS medicoes(
                    id INTEGER PRIMARY KEY,
                    dispositivo TEXT NOT NULL,
                    temperatura REAL NOT NULL,
                    umidade REAL NOT NULL
                        CHECK (umidade BETWEEN 0 AND 100),
                    chuva INTEGER NOT NULL DEFAULT 0
                        CHECK (chuva IN (0, 1)),
                    registrado_em TEXT NOT NULL
                )
            """)

            colunas = conexao.execute(
                "PRAGMA table_info(medicoes)"
            ).fetchall()

            nomes_colunas = [coluna["name"] for coluna in colunas]

            if "chuva" not in nomes_colunas:
                conexao.execute("""
                    ALTER TABLE medicoes
                    ADD COLUMN chuva INTEGER NOT NULL DEFAULT 0
                    CHECK (chuva IN (0, 1))
                """)
    finally:
        conexao.close()


def salvar_medicao(dispositivo, temperatura, umidade, chuva):
    if not isinstance(dispositivo, str) or not dispositivo.strip():
        raise ValueError("Informe um identificador para o dispositivo.")

    for nome, valor in (
        ("temperatura", temperatura),
        ("umidade", umidade),
    ):
        if (
            isinstance(valor, bool)
            or not isinstance(valor, (int, float))
            or not math.isfinite(valor)
        ):
            raise ValueError(f"{nome} precisa ser um número finito.")

    if not 0 <= umidade <= 100:
        raise ValueError("A umidade deve estar entre 0 e 100%.")

    if not isinstance(chuva, bool):
        raise ValueError("Chuva precisa ser verdadeiro ou falso.")

    horario = datetime.now(timezone.utc).isoformat(
        timespec="microseconds"
    )

    conexao = conectar()

    try:
        with conexao:
            conexao.execute("""
                INSERT INTO medicoes(
                    dispositivo,
                    temperatura,
                    umidade,
                    chuva,
                    registrado_em
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                dispositivo.strip(),
                temperatura,
                umidade,
                int(chuva),
                horario,
            ))
    finally:
        conexao.close()


def buscar_ultimas(dispositivo, limite=5):
    conexao = conectar()

    try:
        registros = conexao.execute("""
            SELECT
                dispositivo,
                temperatura,
                umidade,
                chuva,
                registrado_em
            FROM medicoes
            WHERE dispositivo = ?
            ORDER BY id DESC
            LIMIT ?
        """, (dispositivo, limite)).fetchall()

        resultado = []

        for registro in registros:
            item = dict(registro)
            item["chuva"] = bool(item["chuva"])
            resultado.append(item)

        return resultado

    finally:
        conexao.close()
