
#include <DHT.h>
#include <WiFi.h>
#include <HTTPClient.h>

const char* ssid = "<hotspot-ssid>";
const char* password = "<hotspot-password>";

const char* servidor =
  "http://192.168.137.1:5000/api/medicoes";

// DHT11
#define PINO_DHT 4
#define TIPO_DHT DHT11

// Sensor de chuva
#define PINO_CHUVA 5

DHT dht(PINO_DHT, TIPO_DHT);

void setup() {
  Serial.begin(115200);

  WiFi.begin(ssid, password);
  Serial.print("Conectando ao Wi-Fi");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println();
  Serial.println("Wi-Fi conectado!");
  Serial.print("IP do ESP32: ");
  Serial.println(WiFi.localIP());

  dht.begin();
  pinMode(PINO_CHUVA, INPUT);

  Serial.println("Sistema de monitoramento iniciado!");
  Serial.println("-----------------------------------");
}

void loop() {
  float temperatura = dht.readTemperature();
  float umidade = dht.readHumidity();

  int estadoChuva = digitalRead(PINO_CHUVA);
  bool chuva = (estadoChuva == LOW);

  Serial.println("=== LEITURAS DOS SENSORES ===");

  if (isnan(temperatura) || isnan(umidade)) {
    Serial.println("Erro ao ler o DHT11!");
  } else {
    Serial.print("Temperatura: ");
    Serial.print(temperatura);
    Serial.println(" °C");

    Serial.print("Umidade do ar: ");
    Serial.print(umidade);
    Serial.println(" %");

    Serial.print("Chuva: ");
    Serial.println(chuva ? "Detectada" : "Nao detectada");

    if (WiFi.status() == WL_CONNECTED) {
      HTTPClient http;

      http.begin(servidor);
      http.addHeader("Content-Type", "application/json");

      String json = "{";
      json += "\"dispositivo\":\"ESP32-01\",";
      json += "\"temperatura\":" + String(temperatura, 1) + ",";
      json += "\"umidade\":" + String(umidade, 1) + ",";
      json += "\"chuva\":";
      json += chuva ? "true" : "false";
      json += "}";

      int codigoResposta = http.POST(json);

      Serial.print("Resposta da API: ");
      Serial.println(codigoResposta);

      if (codigoResposta > 0) {
        Serial.println(http.getString());
      } else {
        Serial.println("Falha no envio para a API.");
      }

      http.end();
    } else {
      Serial.println("Wi-Fi desconectado!");
    }
  }

  Serial.println("-----------------------------------");
  delay(2000);
}
