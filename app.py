
# INSTALACIÓN DE FLASK:
# 1. cd C:/Users/TuUsuario/Documents/Flask_
# 2. py -m venv venv
# 3. venv/Scripts/activate
# 4. pip install flask
# 5. pip show flask
# 6. python app.py


from flask import Flask, jsonify, request

app = Flask(__name__)

#DICCIONARIO DE DISPOSITIVOS
devices_info = {
    "Router01": {
        "ios": "IOS-XE 17.3",
        "mac": "00:1A:2B:3C:4D:5E",
        "services": ["SSH", "SNMP", "HTTP"],
        "description": "Router principal en el centro de datos"
    },
    "Switch02": {
        "ios": "IOS 15.2",
        "mac": "00:1B:2C:3D:4E:5F",
        "services": ["Telnet", "SNMP"],
        "description": "Switch de acceso en el edificio A"
    },
    "Firewall01": {
        "ios": "ASA 9.8",
        "mac": "00:1C:2D:3E:4F:5A",
        "services": ["VPN", "SSH"],
        "description": "Firewall perimetral"
    }
}

# ESTA ES LA RUTA QUE OPCUPAREMOS PARA 1 DESP. EN POSTMAN (OJO CON LOS PARÁMETROS)
@app.route('/device', methods=['GET'])
def get_device_info():

    #CONSIDERA EN TODAS LAS LLAMDAS A API's UNA FORMA DE PREVENIR ERRORES
    device_name = request.args.get('name')
    if not device_name:
        return jsonify({"error": "Debes proporcionar el parámetro 'name'"}), 400

    #CONSIDERA EN TODAS LAS LLAMDAS A API's UNA FORMA DE PREVENIR ERRORES x2
    device = devices_info.get(device_name)
    if not device:
        return jsonify({"error": f"Dispositivo '{device_name}' no encontrado"}), 404
    
    #PUEDES VERIFICAR LOS DIFERENTES TIPOS DE ERROR 400 & 404

    return jsonify({device_name: device})

# ESTA ES LA RUTA QUE OPCUPAREMOS EN POSTMAN (TODOS LOS DISP.)
@app.route('/devices', methods=['GET'])
def get_all_devices():
    return jsonify(devices_info)

#------------------------------------------------------------------------------------------------------------------------------------------------

# ESTA ES LA RUTA QUE OPCUPAREMOS EN POSTMAN (TODOS LOS DISP.)
@app.route('/devices2', methods=['GET', 'POST']) # <--- AÑADIMOS 'POST'
def handle_devices():
    if request.method == 'GET':
        # Código para la solicitud GET (obtener todos los dispositivos)
        return jsonify(devices_info)
    
    elif request.method == 'POST':
        # Código para la solicitud POST (agregar un nuevo dispositivo)
        
        # 1. Obtener los datos del cuerpo de la solicitud (JSON)
        new_device_data = request.get_json()
        
        # 2. Validar que se enviaron datos
        if not new_device_data:
            return jsonify({"error": "Datos no proporcionados en formato JSON"}), 400

        # 3. Validar que el dispositivo tenga un nombre (clave principal)
        # Se asume que el JSON es: {"NombreDelDispositivo": {"ios": ..., "mac": ..., ...}}
        # Extraemos la clave (nombre) y el valor (datos)
        
        # Se espera un solo par clave-valor en el JSON
        if len(new_device_data) != 1:
            return jsonify({"error": "Formato de datos incorrecto. Se espera un solo dispositivo: {'Nombre': {...}}"}), 400
        
        device_name = list(new_device_data.keys())[0] # Obtiene el nombre del dispositivo
        device_details = new_device_data[device_name] # Obtiene los detalles

        # 4. Validar si el dispositivo ya existe
        if device_name in devices_info:
            return jsonify({"error": f"El dispositivo '{device_name}' ya existe"}), 409 # 409 Conflict
        
        # 5. Validar que los datos del dispositivo sean correctos (ejemplo básico)
        required_keys = ["ios", "mac", "services", "description"]
        if not all(key in device_details for key in required_keys):
            return jsonify({"error": "Faltan campos requeridos. Se necesitan: ios, mac, services, description"}), 400

        # 6. Añadir el nuevo dispositivo
        devices_info[device_name] = device_details
        
        # 7. Responder con el nuevo dispositivo y un código 201 Created
        return jsonify({device_name: devices_info[device_name]}), 201
    
"""
{
    "AccessPoint03": {
        "ios": "AOS 8.5",
        "mac": "00:1D:2E:3F:4A:5B",
        "services": ["SSH", "HTTP"],
        "description": "Punto de acceso para la oficina B"
    }
}
"""
#-----------------------------------------------------------------------------------------------------------------------------------

# ... (Código Flask y diccionario 'devices_info' existentes)

# --- Nueva Ruta para actualizar/reemplazar un dispositivo (PUT) ---
# Usaremos una ruta dinámica que incluya el nombre del dispositivo
@app.route('/devices3/<string:device_name>', methods=['PUT'])
def update_device(device_name):
    # 1. Verificar si el dispositivo existe
    if device_name not in devices_info:
        # Usamos 404 si el recurso que intentamos actualizar no se encuentra
        return jsonify({"error": f"Dispositivo '{device_name}' no encontrado para actualizar"}), 404

    # 2. Obtener los datos del cuerpo de la solicitud (JSON)
    update_data = request.get_json()

    # 3. Validar que se enviaron datos
    if not update_data:
        return jsonify({"error": "Datos no proporcionados en formato JSON para la actualización"}), 400

    # 4. Validar que los datos del dispositivo sean correctos
    # Puesto que es un PUT, se espera el conjunto completo de datos
    required_keys = ["ios", "mac", "services", "description"]
    if not all(key in update_data for key in required_keys):
        return jsonify({"error": "Faltan campos requeridos para el reemplazo completo (PUT). Se necesitan: ios, mac, services, description"}), 400

    # 5. Reemplazar la información del dispositivo
    devices_info[device_name] = update_data

    # 6. Responder con el recurso actualizado y un código 200 OK (o 204 No Content)
    # 200 OK es común cuando se devuelve el recurso
    return jsonify({device_name: devices_info[device_name]}), 200

"""
{
    "ios": "IOS-XE 17.6",  
    "mac": "00:1A:2B:3C:4D:5E",
    "services": ["SSH", "SNMP", "HTTPS", "NETCONF"],  
    "description": "Router principal actualizado en el centro de datos (Reemplazado con PUT)" 
}
"""
#-----------------------------------------------------------------------------------------------------------------------------------

# --- Nueva Ruta para actualizar parcialmente un dispositivo (PATCH) ---
# Usaremos una ruta dinámica que incluya el nombre del dispositivo
@app.route('/devices4/<string:device_name>', methods=['PATCH'])
def patch_device(device_name):
    # 1. Verificar si el dispositivo existe
    if device_name not in devices_info:
        # 404 Not Found si el recurso no existe
        return jsonify({"error": f"Dispositivo '{device_name}' no encontrado para actualización parcial"}), 404

    # 2. Obtener los datos del cuerpo de la solicitud (JSON)
    patch_data = request.get_json()

    # 3. Validar que se enviaron datos
    if not patch_data:
        return jsonify({"error": "Datos no proporcionados en formato JSON para la actualización parcial"}), 400

    # 4. Obtener la información actual del dispositivo
    current_device_info = devices_info[device_name]

    # 5. Aplicar la actualización parcial
    # Iteramos sobre los campos enviados en el PATCH_data
    for key, value in patch_data.items():
        # Validar si la clave existe para evitar añadir campos no deseados
        # Nota: Puedes elegir ser más estricto y solo permitir ciertas claves.
        if key in current_device_info:
            current_device_info[key] = value
        # Manejo especial para la lista de servicios si es necesario (ejemplo)
        elif key == "services" and isinstance(value, list):
             current_device_info["services"] = value
        else:
            # Puedes ignorar la clave o devolver un error 400 si no se debe modificar
            print(f"Advertencia: La clave '{key}' no es un campo modificable o no existe.")
            # Opcional: return jsonify({"error": f"El campo '{key}' no es válido para modificar."}), 400

    # 6. Guardar los cambios (ya se actualizó en el diccionario 'current_device_info', 
    # que es una referencia a 'devices_info[device_name]')
    
    # 7. Responder con el recurso actualizado y un código 200 OK
    return jsonify({device_name: current_device_info}), 200

"""
{
    "ios": "IOS 15.6(3)E",
    "description": "Switch de acceso actualizado en el Edificio A, listo para PoE+." 
    // Los campos "mac" y "services" no se envían y, por lo tanto, no se modifican.
}
"""
#-----------------------------------------------------------------------------------------------------------------------------------

# --- Nueva Ruta para eliminar un dispositivo (DELETE) ---
# Usa el nombre del dispositivo en la URL para especificar qué eliminar.
@app.route('/devices5/<string:device_name>', methods=['DELETE'])
def delete_device(device_name):
    # 1. Verificar si el dispositivo existe
    if device_name not in devices_info:
        # 404 Not Found si el recurso que intentamos eliminar no se encuentra
        return jsonify({"error": f"Dispositivo '{device_name}' no encontrado para eliminar"}), 404

    # 2. Eliminar el dispositivo del diccionario
    try:
        del devices_info[device_name]
        
        # 3. Responder con un código de éxito
        # 204 No Content: Éxito en la eliminación, pero no hay cuerpo de respuesta.
        # 200 OK: Éxito y se devuelve un mensaje de confirmación (común).
        return jsonify({"message": f"Dispositivo '{device_name}' eliminado exitosamente"}), 200

    except Exception as e:
        # Manejo de errores si la eliminación falla por alguna razón (poco probable aquí)
        return jsonify({"error": f"Ocurrió un error al intentar eliminar '{device_name}': {str(e)}"}), 500

"""
@app.route('/', methods=['GET'])
def decir_hola():
    dato_entrada = request.args.get('dato1')
    return "<h1>Dato: "+dato_entrada+ "</h1>"
"""

if __name__ == '__main__':
    app.run(debug=True)