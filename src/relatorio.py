
from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from banco import conectar
from analise import analisar_dispositivo


def interpretar_ambiente(analise):
    temperatura = analise["temperatura_atual"]
    umidade = analise["umidade_atual"]
    tendencia = analise["tendencia"]

    if temperatura >= 35:
        texto_temperatura = (
            "A temperatura atual está muito elevada."
        )
    elif temperatura >= 30:
        texto_temperatura = (
            "A temperatura atual está elevada."
        )
    elif temperatura < 18:
        texto_temperatura = (
            "A temperatura atual está baixa."
        )
    else:
        texto_temperatura = (
            "A temperatura atual está em uma faixa moderada."
        )

    if umidade >= 80:
        texto_umidade = "A umidade relativa do ar está muito elevada."
    elif umidade >= 70:
        texto_umidade = "A umidade relativa do ar está elevada."
    elif umidade < 30:
        texto_umidade = "A umidade relativa do ar está baixa."
    else:
        texto_umidade = "A umidade relativa do ar está em uma faixa adequada."

    chuva = analise["chuva_atual"]
    texto_chuva = (
        "O sensor detecta chuva."
        if chuva else
        "O sensor não detecta chuva."
    )

    if temperatura >= 35 or umidade >= 85:
        situacao = "Alerta"
    elif temperatura >= 30 or umidade >= 70 or umidade < 30:
        situacao = "Atenção"
    else:
        situacao = "Normal"

    interpretacao = (
        f"{texto_temperatura} {texto_umidade} {texto_chuva} "
        f"As medições indicam uma tendência de {tendencia.lower()}."
    )

    if situacao == "Alerta":
        recomendacao = (
            "Recomenda-se atenção às condições ambientais "
            "e acompanhamento das próximas medições."
        )
    elif situacao == "Atenção":
        recomendacao = (
            "Recomenda-se monitorar as próximas medições "
            "para verificar se a condição permanece elevada."
        )
    else:
        recomendacao = (
            "Continue acompanhando as medições ambientais."
        )

    return {
        "situacao": situacao,
        "interpretacao": interpretacao,
        "recomendacao": recomendacao
    }


def gerar_relatorio(dispositivo):
    analise = analisar_dispositivo(dispositivo)

    if "erro" in analise:
        return None

    conexao = conectar()

    try:
        dados = conexao.execute("""
            SELECT temperatura, umidade, chuva, registrado_em
            FROM medicoes
            WHERE dispositivo = ?
            ORDER BY id DESC
            LIMIT 20
        """, (dispositivo,)).fetchall()
    finally:
        conexao.close()

    interpretacao = interpretar_ambiente(analise)
    buffer = BytesIO()

    documento = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm
    )

    estilos = getSampleStyleSheet()
    elementos = []
    agora = datetime.now().astimezone()

    elementos.append(Paragraph(
        "RELATÓRIO DE MONITORAMENTO AMBIENTAL",
        estilos["Title"]
    ))
    elementos.append(Paragraph(
        f"Dispositivo: {dispositivo}",
        estilos["Heading2"]
    ))
    elementos.append(Paragraph(
        f"Relatório gerado em: {agora.strftime('%d/%m/%Y %H:%M:%S')}",
        estilos["Normal"]
    ))
    elementos.append(Spacer(1, 20))

    elementos.append(Paragraph(
        f"Situação ambiental: {interpretacao['situacao']}",
        estilos["Heading2"]
    ))
    elementos.append(Spacer(1, 10))
    elementos.append(Paragraph(
        interpretacao["interpretacao"], estilos["Normal"]
    ))
    elementos.append(Spacer(1, 10))
    elementos.append(Paragraph(
        interpretacao["recomendacao"], estilos["Normal"]
    ))
    elementos.append(Spacer(1, 20))

    elementos.append(Paragraph(
        "Resumo das medições", estilos["Heading2"]
    ))

    resumo = [
        ["Indicador", "Valor"],
        ["Temperatura atual", f"{analise['temperatura_atual']:.2f} °C"],
        ["Temperatura média", f"{analise['media_temperatura']:.2f} °C"],
        ["Temperatura máxima", f"{analise['maxima_temperatura']:.2f} °C"],
        ["Temperatura mínima", f"{analise['minima_temperatura']:.2f} °C"],
        ["Variação térmica", f"{analise['variacao']:.2f} °C"],
        ["Umidade atual", f"{analise['umidade_atual']:.2f} %"],
        ["Umidade média", f"{analise['media_umidade']:.2f} %"],
        ["Chuva atual", "Detectada" if analise["chuva_atual"] else "Não detectada"],
        ["Medições com chuva", str(analise["medicoes_com_chuva"])],
        ["Total de medições", str(analise["total_medicoes"])],
        ["Tendência", analise["tendencia"]]
    ]

    tabela_resumo = Table(resumo, colWidths=[9 * cm, 6 * cm])
    tabela_resumo.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    elementos.append(tabela_resumo)
    elementos.append(Spacer(1, 25))

    elementos.append(Paragraph(
        "Histórico das medições", estilos["Heading2"]
    ))

    historico = [
        ["Data/Hora", "Temperatura", "Umidade", "Chuva"]
    ]

    for item in dados:
        horario = item["registrado_em"]

        try:
            horario = datetime.fromisoformat(horario).astimezone().strftime(
                "%d/%m/%Y %H:%M:%S"
            )
        except ValueError:
            pass

        historico.append([
            horario,
            f"{item['temperatura']:.2f} °C",
            f"{item['umidade']:.2f} %",
            "Sim" if item["chuva"] else "Não"
        ])

    tabela_historico = Table(
        historico,
        colWidths=[6 * cm, 3 * cm, 3 * cm, 2 * cm],
        repeatRows=1
    )
    tabela_historico.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    elementos.append(tabela_historico)
    elementos.append(Spacer(1, 20))

    elementos.append(Paragraph(
        "Observação: a chuva indica o estado detectado pelo sensor "
        "pluviométrico no momento de cada medição.",
        estilos["Normal"]
    ))

    documento.build(elementos)
    buffer.seek(0)

    return buffer
