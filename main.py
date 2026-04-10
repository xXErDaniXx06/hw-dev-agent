import os
import subprocess
import json
from dotenv import load_dotenv
from anthropic import Anthropic

# 1. CARGA DE CONFIGURACIÓN
load_dotenv()
client = Anthropic()

def leer_contexto():
    """Lee las reglas de ingeniería desde el archivo agents.md"""
    try:
        with open("agents.md", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "Eres un ingeniero de hardware experto en Arduino y SDR."

# 2. HERRAMIENTAS DE HARDWARE (MANOS DEL AGENTE)

def obtener_puerto_automatico():
    """Detecta dinámicamente el puerto donde está el Arduino Uno."""
    try:
        resultado = subprocess.run(['arduino-cli', 'board', 'list', '--json'], capture_output=True, text=True)
        datos = json.loads(resultado.stdout)
        # Buscamos en la lista de placas detectadas
        for detected in datos:
            if "matching_boards" in detected:
                for board in detected["matching_boards"]:
                    if "Arduino Uno" in board["name"]:
                        return detected["address"]
        return "COM7" # Puerto por defecto si falla la detección automática
    except Exception:
        return "COM7"

def crear_sketch(codigo_cpp, nombre_carpeta="sketch_agente"):
    """Crea la carpeta y el archivo .ino necesario para arduino-cli."""
    if not os.path.exists(nombre_carpeta):
        os.makedirs(nombre_carpeta)
    
    ruta_archivo = os.path.join(nombre_carpeta, f"{nombre_carpeta}.ino")
    with open(ruta_archivo, "w", encoding="utf-8") as f:
        f.write(codigo_cpp)
    return nombre_carpeta

def compilar_arduino(ruta_sketch):
    """Compila el código usando arduino-cli."""
    comando = ['arduino-cli', 'compile', '--fqbn', 'arduino:avr:uno', ruta_sketch]
    resultado = subprocess.run(comando, capture_output=True, text=True)
    
    if resultado.returncode == 0:
        return f"✅ Compilación exitosa:\n{resultado.stdout}"
    else:
        return f"❌ Error de compilación (revisa la sintaxis):\n{resultado.stderr}"

def subir_arduino(ruta_sketch):
    """Sube el binario compilado a la placa física."""
    puerto = obtener_puerto_automatico()
    comando = ['arduino-cli', 'upload', '-p', puerto, '--fqbn', 'arduino:avr:uno', ruta_sketch]
    resultado = subprocess.run(comando, capture_output=True, text=True)
    
    if resultado.returncode == 0:
        return f"✅ Subida exitosa al puerto {puerto}:\n{resultado.stdout}"
    else:
        return f"❌ Error al subir a la placa:\n{resultado.stderr}"

# 3. DEFINICIÓN DE HERRAMIENTAS PARA LA IA
mis_herramientas = [
    {
        "name": "escribir_y_compilar_arduino",
        "description": "Escribe un código de Arduino (C++) y verifica si compila correctamente.",
        "input_schema": {
            "type": "object",
            "properties": {
                "codigo": {
                    "type": "string",
                    "description": "El código completo en C++ para el Arduino."
                }
            },
            "required": ["codigo"]
        }
    },
    {
        "name": "subir_codigo_a_placa",
        "description": "Sube el código ya compilado a la placa física Arduino Uno.",
        "input_schema": {"type": "object", "properties": {}}
    }
]

# 4. BUCLE PRINCIPAL DEL AGENTE
def iniciar_agente_hw():
    print("🚀 HW-Dev-Agent: Conectado y listo para programar...")
    reglas = leer_contexto()
    
    # Orden inicial del usuario
    mensajes = [
        {"role": "user", "content": "Escribe un programa para que el LED integrado parpadee 3 veces rápido y luego haga una pausa de 1 segundo. Compílalo y súbelo a la placa."}
    ]

    pasos = 1
    while True:
        respuesta = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            system=reglas,
            tools=mis_herramientas,
            messages=mensajes
        )

        if respuesta.stop_reason == "tool_use":
            # Guardamos la intención del asistente
            mensajes.append({"role": "assistant", "content": respuesta.content})
            resultados_batch = []

            # Procesamos cada herramienta solicitada
            for block in respuesta.content:
                if block.type == "tool_use":
                    print(f"🔄 Paso {pasos} - Ejecutando: {block.name}")
                    
                    if block.name == "escribir_y_compilar_arduino":
                        res_texto = compilar_arduino(crear_sketch(block.input["codigo"]))
                    elif block.name == "subir_codigo_a_placa":
                        res_texto = subir_arduino("sketch_agente")
                    else:
                        res_texto = "Herramienta no reconocida."

                    resultados_batch.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": res_texto
                    })
            
            # Devolvemos los resultados a la IA
            mensajes.append({"role": "user", "content": resultados_batch})
            pasos += 1
        else:
            # Respuesta final cuando ya no necesita más herramientas
            print("\n=== INFORME DEL AGENTE ===")
            print(respuesta.content[0].text)
            break

if __name__ == "__main__":
    iniciar_agente_hw()