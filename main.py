import os
import sys
import subprocess
import json
import serial
import time
from dotenv import load_dotenv
from anthropic import Anthropic

# 1. CONFIGURACIÓN INICIAL
load_dotenv()
client = Anthropic()

def leer_contexto():
    """Carga las reglas del archivo agents.md"""
    try:
        with open("agents.md", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "Eres un ingeniero de hardware experto en Arduino y SDR."

# 2. HERRAMIENTAS DE HARDWARE (LAS MANOS) + HERRAMIENTAS DE LECTURA Y ESCRITURA

def obtener_puerto_automatico():
    """Detecta el puerto COM donde está el Arduino Uno."""
    try:
        resultado = subprocess.run(['arduino-cli', 'board', 'list', '--json'], capture_output=True, text=True)
        datos = json.loads(resultado.stdout)
        for detected in datos:
            if "matching_boards" in detected:
                for board in detected["matching_boards"]:
                    if "Arduino Uno" in board["name"]:
                        return detected["address"]
        return "COM7" 
    except Exception:
        return "COM7"

def crear_sketch(codigo_cpp, nombre_carpeta="sketch_agente"):
    if not os.path.exists(nombre_carpeta):
        os.makedirs(nombre_carpeta)
    ruta_archivo = os.path.join(nombre_carpeta, f"{nombre_carpeta}.ino")
    with open(ruta_archivo, "w", encoding="utf-8") as f:
        f.write(codigo_cpp)
    return nombre_carpeta

def compilar_arduino(ruta_sketch):
    comando = ['arduino-cli', 'compile', '--fqbn', 'arduino:avr:uno', ruta_sketch]
    resultado = subprocess.run(comando, capture_output=True, text=True)
    if resultado.returncode == 0:
        return f"✅ Compilación exitosa:\n{resultado.stdout}"
    else:
        return f"❌ Error de compilación:\n{resultado.stderr}"

def subir_arduino(ruta_sketch):
    puerto = obtener_puerto_automatico()
    comando = ['arduino-cli', 'upload', '-p', puerto, '--fqbn', 'arduino:avr:uno', ruta_sketch]
    resultado = subprocess.run(comando, capture_output=True, text=True)
    if resultado.returncode == 0:
        return f"✅ Subida exitosa al puerto {puerto}:\n{resultado.stdout}"
    else:
        return f"❌ Error al subir a la placa:\n{resultado.stderr}"

def leer_monitor_serie(segundos=3):
    """Escucha el puerto serie y devuelve lo que diga el Arduino."""
    puerto = obtener_puerto_automatico()
    try:
        # 9600 es el estándar, Claude deberá usar Serial.begin(9600)
        with serial.Serial(puerto, 9600, timeout=1) as ser:
            time.sleep(2) # Tiempo para que el Arduino reinicie tras conectar
            ser.reset_input_buffer()
            
            lineas = []
            inicio = time.time()
            while time.time() - inicio < segundos:
                if ser.in_waiting > 0:
                    linea = ser.readline().decode('utf-8', errors='ignore').strip()
                    if linea:
                        lineas.append(linea)
            
            return "\n".join(lineas) if lineas else "No se recibió texto (¿olvidaste Serial.begin(9600) o Serial.println()?)."
    except Exception as e:
        return f"❌ Error de conexión serie: {str(e)}"

# --- NUEVAS HERRAMIENTAS DE LECTURA Y ESCRITURA ---

def listar_archivos_repo():
    """Lista los archivos en el directorio actual para que el agente se ubique."""
    archivos = [f for f in os.listdir('.') if os.path.isfile(f) or os.path.isdir(f)]
    return f"Archivos en el repositorio: {', '.join(archivos)}"

def leer_archivo_especifico(ruta):
    """Permite al agente leer el contenido de un .ino o .cpp existente."""
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"❌ Error al leer {ruta}: {str(e)}"

# --- MODIFICAMOS LA DE ESCRITURA PARA QUE SEA FLEXIBLE ---
def escribir_archivo_hardware(ruta, contenido):
    """Escribe o modifica cualquier archivo del repositorio."""
    try:
        # Si es un .ino, nos aseguramos de que esté en una carpeta con su mismo nombre
        if ruta.endswith(".ino"):
            nombre_carpeta = ruta.replace(".ino", "")
            if not os.path.exists(nombre_carpeta):
                os.makedirs(nombre_carpeta)
            ruta_final = os.path.join(nombre_carpeta, ruta)
        else:
            ruta_final = ruta
            
        with open(ruta_final, "w", encoding="utf-8") as f:
            f.write(contenido)
        return f"✅ Archivo {ruta_final} actualizado correctamente."
    except Exception as e:
        return f"❌ Error al escribir: {str(e)}"

# 3. DEFINICIÓN DE HERRAMIENTAS PARA EL CEREBRO (API)
mis_herramientas = [
    {
        "name": "listar_archivos_repo",
        "description": "Lista los archivos del repositorio actual.",
        "input_schema": {"type": "object", "properties": {}}
    },
    {
        "name": "leer_archivo_especifico",
        "description": "Lee el contenido de un archivo (ej: un .ino existente).",
        "input_schema": {
            "type": "object",
            "properties": {
                "ruta": {"type": "string", "description": "Nombre del archivo a leer."}
            },
            "required": ["ruta"]
        }
    },
    {
        "name": "escribir_y_compilar_arduino",
        "description": "Escribe el código en un archivo .ino y lo compila.",
        "input_schema": {
            "type": "object",
            "properties": {
                "nombre_archivo": {"type": "string", "description": "Nombre del archivo (ej: mi_proyecto.ino)."},
                "codigo": {"type": "string", "description": "Contenido del código C++."}
            },
            "required": ["nombre_archivo", "codigo"]
        }
    },
    # Mantener subir_codigo_a_placa y leer_monitor_serie igual...
]

# 4. BUCLE DE EJECUCIÓN
def iniciar_agente_hw():
    print("🚀 HW-Dev-Agent: Conectado. Controlando Arduino...")
    reglas = leer_contexto()
    
    # --- CAPTURA DE MENSAJE DINÁMICO ---
    # Si el usuario escribe algo después del comando, lo usamos. 
    # Si no, usamos una orden por defecto.
    if len(sys.argv) > 1:
        orden_usuario = " ".join(sys.argv[1:])
    else:
        orden_usuario = "Analiza el repositorio actual y dime qué archivos de hardware encuentras."

    mensajes = [
        {"role": "user", "content": orden_usuario}
    ]

    pasos = 1
    while True:
        respuesta = client.messages.create(
            model="claude-sonnet-4-6", # Tu modelo preferido
            max_tokens=1024,
            system=reglas,
            tools=mis_herramientas,
            messages=mensajes
        )

        if respuesta.stop_reason == "tool_use":
            mensajes.append({"role": "assistant", "content": respuesta.content})
            resultados_batch = []

            for block in respuesta.content:
                if block.type == "tool_use":
                    print(f"🔄 Paso {pasos} - Acción: {block.name}")
                    
                    if block.name == "escribir_y_compilar_arduino":
                        # Ahora usamos el nombre que la IA decida o el del archivo actual
                        nombre_f = block.input.get("nombre_archivo", "sketch_agente.ino")
                        codigo_f = block.input["codigo"]
                        
                        print(f"✍️ Escribiendo y compilando: {nombre_f}")
                        ruta = crear_sketch(codigo_f, nombre_f.replace(".ino", ""))
                        res = compilar_arduino(ruta)
                    elif block.name == "subir_codigo_a_placa":
                        res = subir_arduino("sketch_agente")
                    elif block.name == "leer_monitor_serie":
                        res = leer_monitor_serie(block.input.get("segundos", 3))
                    else:
                        res = "Herramienta desconocida."

                    resultados_batch.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": res
                    })
            
            mensajes.append({"role": "user", "content": resultados_batch})
            pasos += 1
        else:
            print("\n=== REPORTE FINAL DEL INGENIERO ===")
            print(respuesta.content[0].text)
            break

if __name__ == "__main__":
    iniciar_agente_hw()