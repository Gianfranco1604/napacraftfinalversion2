NapaCraft - Página Web de Regalos Personalizados

Página web desarrollada con Python + Flask para la tienda Napa Craft.
Permite gestionar productos, registrar clientes y recibir mensajes de contacto.

REQUISITOS

- Python 3.x instalado
- pip (viene con Python)


INSTALACIÓN

1. Descarga o clona el proyecto
2. Abre la carpeta del proyecto en la terminal
3. Instala las dependencias:

pip install flask gunicorn werkzeug


ESTRUCTURA DEL PROYECTO
napacraft-flask/
├── app.py                  Servidor principal Flask
├── requirements.txt        Dependencias del proyecto
├── Procfile                Configuración para Render
├── generar_registros.py    Script para generar 50 clientes simulados
├── data/
│   ├── registros.txt       Clientes registrados
│   ├── productos.txt       Catálogo de productos
│   └── contactos.json      Mensajes de contacto
├── templates/
│   ├── index.html          Página principal de la tienda
│   ├── login.html          Página de inicio de sesión
│   ├── registro.html       Página de registro
│   └── admin.html          Panel de administrador
└── static/
    ├── css/
    │   └── styles.css      Estilos de la página
    ├── js/
    │   └── main.js         Lógica del frontend
    └── img/
        ├── logo.png
        ├── hero-bg.png
        └── productos/      


EJECUTAR EL PROYECTO

1. Abre la terminal en la carpeta del proyecto
2. Ejecuta:

python app.py


3. Abre el navegador y entra a al enlace que te de.



RUTAS DISPONIBLES

| Ruta | Descripción |
|---|---|
| / | Página principal de la tienda |
| /login | Iniciar sesión |
| /registro | Registrar nuevo cliente |
| /logout | Cerrar sesión |
| /admin | Panel de administrador |
| /admin/producto/agregar | Agregar producto (POST) |
| /admin/producto/editar/<id> | Editar producto (POST) |
| /admin/producto/eliminar/<id> | Eliminar producto |
| /admin/cliente/eliminar/<usuario> | Eliminar cliente |
| /api/contacto | Guardar mensaje de contacto (POST) |


CREDENCIALES DE ADMINISTRADOR

Usuario:    gian
Contraseña: 12345

El administrador puede:
- Agregar, editar y eliminar productos del catálogo
- Ver y eliminar clientes registrados
- Ver la tienda desde el botón "Ver tienda"


GENERAR CLIENTES SIMULADOS

Para generar 50 clientes de prueba en registros.txt ejecuta:

python generar_registros.py

Los clientes se crean con el formato:
- Usuario: cliente01, cliente02 ... cliente50
- Contraseña: pass012024, pass022024 ... pass502024


ARCHIVOS DE DATOS

Los datos se guardan en archivos de texto dentro de la carpeta data/:

- registros.txt   → un cliente por línea en formato: usuario,contraseña
- productos.txt   → un producto por línea en formato: id|nombre|precio|descripcion|imagen
- contactos.json  → mensajes del formulario de contacto en formato JSON


PUBLICAR EN INTERNET (GitHub + Render)

1. Sube el proyecto a un repositorio público en GitHub
2. Entra a https://render.com y crea una cuenta
3. Crea un nuevo Web Service conectando tu repositorio de GitHub
4. Configura:
   - Build Command: pip install -r requirements.txt
   - Start Command: gunicorn app:app
5. Haz clic en Deploy y espera 2 a 5 minutos
6. Render te dará un enlace público como: https://napacraft.onrender.com


TECNOLOGÍAS USADAS

- Python 3
- Flask (framework web)
- Gunicorn (servidor de producción)
- HTML5 + CSS3 + JavaScript
- GitHub (control de versiones)
- Render (hosting gratuito)
