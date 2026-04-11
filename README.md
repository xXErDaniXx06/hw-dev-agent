# ⚡ HW-Dev-Agent

> **Tu Ingeniero Embebido y SDR personal en la terminal.**

**HW-Dev-Agent** es un agente autónomo impulsado por IA, diseñado específicamente para escribir, analizar, compilar y flashear código de hardware (Arduino / C++) e interactuar con proyectos de **Software Defined Radio (SDR)**. 

El agente actúa como un asistente sénior experto en **DSP** e **Ingeniería Integrada**, capaz de entender el entorno de tu repositorio, generar scripts, comunicarse directamente con tus placas a través del puerto serie y optimizar cada ciclo de reloj.

---

## ✨ Características Principales

- 🤖 **Conocimiento Especializado**: Programado para evitar `delay()` y el objeto `String` en C++, reduciendo bloqueos y la fragmentación del heap. 
- 🔨 **Compilación Automática**: Usa `arduino-cli` en segundo plano para compilar, reportar errores en tiempo real y solucionarlos de forma autónoma.
- 📡 **Gestión de RF (SDR)**: Mantiene flujos de atención segura (ganancia, frecuencias de muestreo correctas de Nyquist) antes de iniciar misiones de transmisión orientadas a hardware (ej. LimeSDR).
- 🔌 **Monitor Serie Autónomo**: Se conecta y lee activamente el entorno serie local para debuggeo sin que tú debas mirar.
- 🛡️ **Prevención de Daños**: Analiza el código buscando posibles interacciones peligrosas y prioriza siempre la integridad de tu capa de hardware.

---

## 🛠️ Requisitos Previos

Para que todo funcione a la perfección, necesitas este pequeño stack:

1. **Python 3.8 o superior**.
2. **[Arduino CLI](https://arduino.github.io/arduino-cli/latest/)**: Debe estar instalado en el sistema y agregado al `PATH` global de tus variables de entorno para que el agente pueda detectarlo.
3. Hardware a la mano (Arduino Uno conectado u otros componentes SDR).

---

## 📦 Instalación

1. **Clona el repositorio** en tu equipo local:
   ```bash
   git clone https://github.com/tu-usuario/hw-dev-agent.git
   cd hw-dev-agent
   ```

2. **Crea y activa un entorno virtual** (opcional pero muy recomendado):
   ```bash
   python -m venv .venv
   
   # En Windows:
   .venv\Scripts\activate
   # En Linux / Mac:
   source .venv/bin/activate
   ```

3. **Instala las dependencias**:
   ```bash
   pip install anthropic python-dotenv pyserial
   ```

4. **Variables de Entorno**:
   Crea un archivo `.env` en la raíz del proyecto y agrega tus credenciales.
   ```env
   ANTHROPIC_API_KEY="sk-ant-tu-clave-aqui..."
   ```

> [!NOTE]
> El archivo `main.py` está configurado para cargar estas variables en cada ejecución. También es posible definir esta variable de forma global en tu OS, aspecto muy útil para cuando interactúes de forma global (ver *Configuración Global* a continuación).

---

## 🌍 Configuración Global (Ejecutar desde cualquier repositorio)

¿Quieres crear un archivo de Arduino y que te lo flasheen estando en un directorio totalmente nuevo? Necesitamos indicarle al sistema que tu agente sea accesible de manera global.

### En Windows (PowerShell)

1. Abre tu terminal de PowerShell y edita tu perfil:
   ```powershell
   notepad $PROFILE
   ```
   *(Si un aviso indica que la ruta no existe, crear la carpeta es totalmente seguro y es el proceder por defecto de Windows).*
   
2. Pega la siguiente función al final de tu documento, cambiando la ruta a la ubicación donde has clonado el repositorio:
   ```powershell
   function hw-agent {
       # Asegúrate de colocar la ruta exacta de tu proyecto
       $scriptPath = "C:\Users\tu_usuario\Documents\hw-dev-agent\main.py"
       python $scriptPath $args
   }
   ```
3. Guarda el archivo y reinicia PowerShell o actualiza con `. $PROFILE`.

> [!TIP]
> Dado que invocarás la herramienta en diferentes carpetas, **es indispensable** que o bien tengas `ANTHROPIC_API_KEY` guardado como variable de sistema de Windows, o cambies tu script `main.py` (Línea 11) para buscar la ruta absoluta de origen: `load_dotenv('C:/ruta/a/hw-dev-agent/.env')`. También el archivo `agents.md` debe estar en una ruta globalizada si haces este cambio.

### En Linux / Mac (Bash / Zsh)

1. Abre tu script de profile local (`~/.bashrc`, `~/.zshrc`):
   ```bash
   nano ~/.bashrc
   ```
2. Agrega el siguiente `alias`:
   ```bash
   alias hw-agent='python3 /ruta/absoluta/a/hw-dev-agent/main.py'
   ```
3. Recarga tu terminal:
   ```bash
   source ~/.bashrc
   ```

---

## 🚀 Ejemplos de Uso

A partir de ahora, solo posicionate en tu directorio de trabajo y llama al asistente:

> **Analizar código en la carpeta actual:**
> ```bash
> hw-agent "Analiza este repositorio y revisa si en mi script .ino uso delay, si es así conviértelo a formato millis()."
> ```

> **Creación e instalación automatizada:**
> ```bash
> hw-agent "Crea un sketch donde controlemos 2 motores DC usando el Driver L298N. Añade los comentarios pertinentes de las lógicas conectadas, súbelo a mi placa e infórmame del resultado."
> ```

> **Asesoramiento seguro (LimeSDR/SDR):**
> ```bash
> hw-agent "Queremos configurar una transmisión LoRa con LimeSDR en la banda ISM. Redacta cómo se vería la estructura en Python."
> ```

---

## ⚠️ Seguridad y Consideraciones Hardware

Antes de dar control total de flasheo a una unidad automática, recuerda sus premisas de protección incorporadas:

> [!CAUTION]  
> **Comportamiento en Hardware**
> Si en algún momento la IA solicita escribir un voltaje alto (ej: 5V en un chip que acepta nativamente 3.3V o enviar RF a gran intensidad sin antenas), es vital aplicar tu propio sentido común y detenerla.

> [!IMPORTANT]
> El Agente por reglas nativas revisará dos cosas cruciales antes de actuar:
> 1. Que tus amplificadores de **SDR no se quemen por subidas de ganancia** accidentales trabajando con LNA/PA.
> 2. Que **los tipos de datos de C++ y Arduino sean eficientes** (No usar objetos de fragmentación global) frente a RAM pequeña tipo ATMega328P.

<br>
<p align="center">
  <i>Construido para hacer que desarrollar sobre Hardware sea estético, ágil e interactivo.</i>
</p>
