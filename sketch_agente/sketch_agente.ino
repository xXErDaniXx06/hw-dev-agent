
// ============================================================
// Sketch: Hello Agent Serial
// Descripción: Envía "HOLA AGENTE" por puerto serie cada 1 s
//              de forma no bloqueante usando millis().
// Pines de hardware utilizados:
//   - TX (pin 1): transmisión serie hacia el PC (interno)
//   - RX (pin 0): recepción serie desde el PC (interno)
// ============================================================

// --- Constantes de temporización ---
static const unsigned long INTERVALO_MS = 1000UL; // 1 segundo

// --- Variables de estado ---
static unsigned long ultimoEnvio = 0;

// --- Mensaje como char array (evitamos clase String) ---
static const char MENSAJE[] = "HOLA AGENTE";

void setup() {
  Serial.begin(9600);
  // Esperamos a que el puerto serie esté listo (útil en Leonardo/Micro)
  while (!Serial) {
    ; // Espera activa sólo en placas con USB nativo
  }
  Serial.println(F("--- Sistema iniciado ---"));
}

void loop() {
  unsigned long ahora = millis();

  // Lógica no bloqueante: sólo enviamos si pasó el intervalo
  if (ahora - ultimoEnvio >= INTERVALO_MS) {
    ultimoEnvio = ahora;
    Serial.println(MENSAJE);
  }
}
