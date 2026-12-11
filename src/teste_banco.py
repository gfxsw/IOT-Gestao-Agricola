from banco import criar_banco, salvar_medicao, buscar_ultimas

dispositivo = "ESP32-TEST"

print("Criando banco...")
criar_banco()

print("Salvando medição...")
salvar_medicao(
    dispositivo,
    28.5,
    65
)

print("Buscando dados...")

medicoes = buscar_ultimas(dispositivo)

for item in medicoes:
    print(item)