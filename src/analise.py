
from banco import conectar


def analisar_dispositivo(dispositivo):
    conexao = conectar()

    try:
        dados = conexao.execute("""
            SELECT temperatura, umidade, chuva
            FROM medicoes
            WHERE dispositivo = ?
            ORDER BY id DESC
        """, (dispositivo,)).fetchall()
    finally:
        conexao.close()

    if not dados:
        return {"erro": "Nenhuma medição encontrada"}

    temperaturas = [item["temperatura"] for item in dados]
    umidades = [item["umidade"] for item in dados]

    temperatura_atual = temperaturas[0]
    umidade_atual = umidades[0]
    chuva_atual = bool(dados[0]["chuva"])

    media_temperatura = sum(temperaturas) / len(temperaturas)
    media_umidade = sum(umidades) / len(umidades)

    maxima = max(temperaturas)
    minima = min(temperaturas)
    variacao = maxima - minima

    if temperatura_atual > media_temperatura:
        tendencia = "Aquecendo"
    elif temperatura_atual < media_temperatura:
        tendencia = "Resfriando"
    else:
        tendencia = "Estável"

    return {
        "temperatura_atual": temperatura_atual,
        "umidade_atual": umidade_atual,
        "chuva_atual": chuva_atual,
        "medicoes_com_chuva": sum(
            1 for item in dados if item["chuva"]
        ),
        "total_medicoes": len(dados),
        "media_temperatura": round(media_temperatura, 2),
        "media_umidade": round(media_umidade, 2),
        "maxima_temperatura": maxima,
        "minima_temperatura": minima,
        "variacao": round(variacao, 2),
        "tendencia": tendencia
    }
