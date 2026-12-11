from flask import Flask, jsonify, request, send_file
from flask_cors import CORS

from banco import criar_banco, salvar_medicao, buscar_ultimas
from analise import analisar_dispositivo
from relatorio import gerar_relatorio


app = Flask(__name__)
CORS(app)

criar_banco()

@app.route("/")
def inicio():
    return jsonify({
        "sistema": "Monitoramento Ambiental IoT",
        "status": "online"
    })


@app.route("/api/medicoes", methods=["POST"])
def receber_medicao():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({"erro": "Envie um JSON válido."}), 400

    campos = ("dispositivo", "temperatura", "umidade", "chuva")

    if any(campo not in dados for campo in campos):
        return jsonify({
            "erro": "Informe dispositivo, temperatura, umidade e chuva."
        }), 400

    try:
        salvar_medicao(
            dados["dispositivo"],
            dados["temperatura"],
            dados["umidade"],
            dados["chuva"]
        )
    except (ValueError, TypeError) as erro:
        return jsonify({"erro": str(erro)}), 400

    return jsonify({
        "mensagem": "Medição recebida com sucesso",
        "dispositivo": dados["dispositivo"],
        "temperatura": dados["temperatura"],
        "umidade": dados["umidade"],
        "chuva": dados["chuva"]
    }), 200


@app.route("/api/medicoes/<dispositivo>", methods=["GET"])
def consultar_medicoes(dispositivo):
    return jsonify(buscar_ultimas(dispositivo))


@app.route("/api/analise/<dispositivo>", methods=["GET"])
def consultar_analise(dispositivo):
    return jsonify(analisar_dispositivo(dispositivo))


@app.route("/api/relatorio/<dispositivo>", methods=["GET"])
def gerar_relatorio_pdf(dispositivo):
    pdf = gerar_relatorio(dispositivo)

    if pdf is None:
        return jsonify({
            "erro": "Nenhuma medição encontrada"
        }), 404

    return send_file(
        pdf,
        mimetype="application/pdf",
        as_attachment=False,
        download_name=f"relatorio_{dispositivo}.pdf"
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
