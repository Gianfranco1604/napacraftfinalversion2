#servidor principal flask
#maneja rutas, login, registro, admin y CRUD de productos

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import os, json
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'napacraft_secret_2026'

#rutas de archivos de datos
DATA_DIR      = os.path.join(os.path.dirname(__file__), 'data')
REGISTROS_TXT = os.path.join(DATA_DIR, 'registros.txt')
PRODUCTOS_TXT = os.path.join(DATA_DIR, 'productos.txt')
IMG_DIR       = os.path.join(os.path.dirname(__file__), 'static', 'img', 'productos')

#crear carpetas si no existen
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(IMG_DIR,  exist_ok=True)

#credenciales del administrador fijo
ADMIN_USER = 'gian'
ADMIN_PASS = '12345'

#extensiones de imagen permitidas
ALLOWED = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED


# HELPERS — CLIENTES (registros.txt)

def leer_registros():
    #lee todos los clientes guardados en registros.txt
    if not os.path.exists(REGISTROS_TXT):
        return []
    clientes = []
    with open(REGISTROS_TXT, 'r', encoding='utf-8') as f:
        for linea in f:
            linea = linea.strip()
            if linea:
                partes = linea.split(',')
                if len(partes) >= 2:
                    clientes.append({'usuario': partes[0], 'contrasena': partes[1]})
    return clientes

def guardar_registro(usuario, contrasena):
    #agrega un nuevo cliente al archivo registros.txt
    with open(REGISTROS_TXT, 'a', encoding='utf-8') as f:
        f.write(f"{usuario},{contrasena}\n")

def usuario_existe(usuario):
    #verifica si un nombre de usuario ya está registrado
    return any(c['usuario'] == usuario for c in leer_registros())


# HELPERS — PRODUCTOS (productos.txt)

def leer_productos():
    #lee todos los productos guardados en productos.txt
    if not os.path.exists(PRODUCTOS_TXT):
        return []
    productos = []
    with open(PRODUCTOS_TXT, 'r', encoding='utf-8') as f:
        for linea in f:
            linea = linea.strip()
            if linea:
                partes = linea.split('|')
                if len(partes) >= 3:
                    productos.append({
                        'id':          partes[0],
                        'nombre':      partes[1],
                        'precio':      partes[2],
                        'descripcion': partes[3] if len(partes) > 3 else '',
                        'imagen':      partes[4] if len(partes) > 4 else ''
                    })
    return productos

def guardar_productos(productos):
    #reescribe el archivo productos.txt con la lista actualizada
    with open(PRODUCTOS_TXT, 'w', encoding='utf-8') as f:
        for p in productos:
            f.write(f"{p['id']}|{p['nombre']}|{p['precio']}|{p['descripcion']}|{p['imagen']}\n")

def nuevo_id_producto():
    #genera un ID único para cada producto nuevo
    productos = leer_productos()
    if not productos:
        return '1'
    return str(max(int(p['id']) for p in productos) + 1)


# RUTAS PRINCIPALES

@app.route('/')
def index():
    #pagina principal de la tienda, pasa los productos dinámicos
    productos = leer_productos()
    return render_template('index.html', productos=productos)


#login
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = ''
    if request.method == 'POST':
        usuario    = request.form.get('usuario', '').strip()
        contrasena = request.form.get('contrasena', '').strip()

        #verifica si es el admin fijo
        if usuario == ADMIN_USER and contrasena == ADMIN_PASS:
            session['usuario']  = usuario
            session['es_admin'] = True
            return redirect(url_for('admin'))

        #verifica si es un cliente registrado
        for c in leer_registros():
            if c['usuario'] == usuario and c['contrasena'] == contrasena:
                session['usuario']  = usuario
                session['es_admin'] = False
                return redirect(url_for('index'))

        error = 'Usuario o contraseña incorrectos.'
    return render_template('login.html', error=error)


#registro de nuevo cliente
@app.route('/registro', methods=['GET', 'POST'])
def registro():
    error   = ''
    mensaje = ''
    if request.method == 'POST':
        usuario    = request.form.get('usuario', '').strip()
        contrasena = request.form.get('contrasena', '').strip()

        if not usuario or not contrasena:
            error = 'Completa todos los campos.'
        elif usuario == ADMIN_USER:
            error = 'Ese nombre de usuario no está disponible.'
        elif usuario_existe(usuario):
            error = 'Ese usuario ya existe.'
        else:
            guardar_registro(usuario, contrasena)
            mensaje = '¡Registro exitoso! Ya puedes iniciar sesión.'

    return render_template('registro.html', error=error, mensaje=mensaje)


#cerrar sesion
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


#PANEL DE ADMINISTRADOR

def require_admin():
    #verifica que el usuario sea administrador
    return session.get('es_admin') == True

@app.route('/admin')
def admin():
    if not require_admin():
        return redirect(url_for('login'))
    clientes  = leer_registros()
    productos = leer_productos()
    return render_template('admin.html', clientes=clientes, productos=productos)


#CRUD productos

@app.route('/admin/producto/agregar', methods=['POST'])
def agregar_producto():
    #agrega un producto nuevo con nombre, precio, descripción e imagen
    if not require_admin():
        return redirect(url_for('login'))

    nombre      = request.form.get('nombre', '').strip()
    precio      = request.form.get('precio', '').strip()
    descripcion = request.form.get('descripcion', '').strip()
    imagen_nombre = ''

    #guardar imagen si es que se subio una
    if 'imagen' in request.files:
        archivo = request.files['imagen']
        if archivo and archivo.filename and allowed_file(archivo.filename):
            nombre_seguro = secure_filename(archivo.filename)
            #evitar colisiones con el id
            pid = nuevo_id_producto()
            ext = nombre_seguro.rsplit('.', 1)[1].lower()
            imagen_nombre = f"prod_{pid}.{ext}"
            archivo.save(os.path.join(IMG_DIR, imagen_nombre))

    #validacion de entrada: el precio debe ser un numero valido y mayor a 0(error corregido)
    precio_valido = False
    try:
        if float(precio) > 0:
            precio_valido = True
    except ValueError:
        precio_valido = False

    if nombre and precio_valido:
        productos = leer_productos()
        productos.append({
            'id':          nuevo_id_producto(),
            'nombre':      nombre,
            'precio':      precio,
            'descripcion': descripcion,
            'imagen':      imagen_nombre
        })
        guardar_productos(productos)

    return redirect(url_for('admin'))


@app.route('/admin/producto/editar/<pid>', methods=['POST'])
def editar_producto(pid):
    #modifica los datos de un producto existente
    if not require_admin():
        return redirect(url_for('login'))

    nombre      = request.form.get('nombre', '').strip()
    precio      = request.form.get('precio', '').strip()
    descripcion = request.form.get('descripcion', '').strip()
    productos   = leer_productos()

    #validacion de entradas: nombre y precio son obligatorios
    if not nombre or not precio:
        return redirect(url_for('admin'))

    for p in productos:
        if p['id'] == pid:
            p['nombre']      = nombre
            p['precio']      = precio
            p['descripcion'] = descripcion

            #si se subio una nueva imagen, reemplazar
            if 'imagen' in request.files:
                archivo = request.files['imagen']
                if archivo and archivo.filename and allowed_file(archivo.filename):
                    nombre_seguro = secure_filename(archivo.filename)
                    ext = nombre_seguro.rsplit('.', 1)[1].lower()
                    imagen_nombre = f"prod_{pid}.{ext}"
                    archivo.save(os.path.join(IMG_DIR, imagen_nombre))
                    p['imagen'] = imagen_nombre

    guardar_productos(productos)
    return redirect(url_for('admin'))


@app.route('/admin/producto/eliminar/<pid>')
def eliminar_producto(pid):
    #elimina un producto de la lista
    if not require_admin():
        return redirect(url_for('login'))
    productos = [p for p in leer_productos() if p['id'] != pid]
    guardar_productos(productos)
    return redirect(url_for('admin'))


#CRUD clientes

@app.route('/admin/cliente/eliminar/<usuario>')
def eliminar_cliente(usuario):
    #elimina un cliente del archivo registros.txt
    if not require_admin():
        return redirect(url_for('login'))
    clientes = [c for c in leer_registros() if c['usuario'] != usuario]
    with open(REGISTROS_TXT, 'w', encoding='utf-8') as f:
        for c in clientes:
            f.write(f"{c['usuario']},{c['contrasena']}\n")
    return redirect(url_for('admin'))


#endpoint de contacto(guarda mensajes en json)
@app.route('/api/contacto', methods=['POST'])
def contacto():
    data    = request.get_json()
    nombre  = data.get('nombre', '').strip()
    correo  = data.get('correo', '').strip()
    mensaje = data.get('mensaje', '').strip()

    #validacion de entradas: ningun campo puede estar vacio
    if not nombre or not correo or not mensaje:
        return jsonify({'success': False, 'error': 'Todos los campos son obligatorios.'}), 400

    #validacion de formato de correo (debe contener @ y un punto despues)
    if '@' not in correo or '.' not in correo.split('@')[-1]:
        return jsonify({'success': False, 'error': 'El correo no tiene un formato valido.'}), 400

    archivo = os.path.join(DATA_DIR, 'contactos.json')
    contactos = []
    if os.path.exists(archivo):
        with open(archivo, 'r', encoding='utf-8') as f:
            try:
                contactos = json.load(f)
            except:
                contactos = []
    contactos.append({
        'nombre':  nombre,
        'correo':  correo,
        'mensaje': mensaje
    })
    with open(archivo, 'w', encoding='utf-8') as f:
        json.dump(contactos, f, ensure_ascii=False, indent=2)
    return jsonify({'success': True})


if __name__ == '__main__':
    app.run(debug=True)
