
// ============================================================
//  Proyecto : Blink 3x rápido + pausa 1 segundo (non-blocking)
//  Placa    : Arduino Uno
// ============================================================
//  MAPA DE PINES
//  - Pin 13 : LED integrado (OUTPUT) — controlado internamente
// ============================================================

// --- Constantes de hardware ---
static const uint8_t PIN_LED = 13;

// --- Temporización (ms) ---
static const uint16_t T_LED_ON    =  100;   // tiempo encendido por parpadeo
static const uint16_t T_LED_OFF   =  100;   // tiempo apagado entre parpadeos
static const uint16_t T_PAUSA     = 1000;   // pausa al final de la secuencia
static const uint8_t  N_BLINKS    =    3;   // número de parpadeos rápidos

// --- Máquina de estados ---
enum Estado : uint8_t {
  EST_LED_ON = 0,
  EST_LED_OFF,
  EST_PAUSA
};

static Estado     estadoActual  = EST_LED_ON;
static uint8_t    contParpadeos = 0;
static uint32_t   tAnterior     = 0;

// ============================================================
void setup() {
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, HIGH);   // Arranca con el LED encendido
  tAnterior = millis();
}

// ============================================================
void loop() {
  uint32_t tAhora = millis();

  switch (estadoActual) {

    // --- LED encendido durante T_LED_ON ms ---
    case EST_LED_ON:
      if ((tAhora - tAnterior) >= T_LED_ON) {
        digitalWrite(PIN_LED, LOW);
        tAnterior = tAhora;
        estadoActual = EST_LED_OFF;
      }
      break;

    // --- LED apagado durante T_LED_OFF ms ---
    case EST_LED_OFF:
      if ((tAhora - tAnterior) >= T_LED_OFF) {
        contParpadeos++;
        tAnterior = tAhora;

        if (contParpadeos >= N_BLINKS) {
          // Secuencia completa → entrar en pausa
          contParpadeos = 0;
          estadoActual  = EST_PAUSA;
        } else {
          // Todavía quedan parpadeos
          digitalWrite(PIN_LED, HIGH);
          estadoActual = EST_LED_ON;
        }
      }
      break;

    // --- Pausa de T_PAUSA ms con LED apagado ---
    case EST_PAUSA:
      if ((tAhora - tAnterior) >= T_PAUSA) {
        tAnterior = tAhora;
        // Reiniciar secuencia
        digitalWrite(PIN_LED, HIGH);
        estadoActual = EST_LED_ON;
      }
      break;

    // --- Estado desconocido: recuperación segura ---
    default:
      estadoActual  = EST_PAUSA;
      contParpadeos = 0;
      break;
  }
}
