# TiendaTech - Plataforma de E-Commerce

Una simulación completa de comercio electrónico desarrollada con Python y Flask. Este sistema implementa una arquitectura orientada a objetos con herencia polimórfica para gestionar diferentes tipos de productos, junto con un sistema de control de roles y un flujo transaccional.

---

## Características Principales

*   **Arquitectura de Datos:** Herencia polimórfica para gestionar catálogos de productos Físicos, Digitales y Perecibles.
*   **Seguridad y Roles:** Decoradores de autenticación personalizados para aislar las herramientas de Administración de la vista de Clientes.
*   **Motor Transaccional:** Carrito de compras seguro basado en sesiones web, con validación de stock en tiempo real y deducción de inventario.
*   **Facturación Automatizada:** Generación instantánea de recibos en formato PDF al concretar exitosamente el pago.
*   **Diseño UI/UX:** Interfaz limpia en modo oscuro, utilizando una paleta de colores fríos y componentes adaptativos.

---

## Tecnologías Utilizadas

*   **Backend y Persistencia:** Python 3, Flask, Flask-SQLAlchemy.
*   **Frontend y Vistas:** HTML5, Jinja2, CSS3, Bootstrap 5.3.
*   **Utilidades Adicionales:** Werkzeug (procesamiento seguro de imágenes) y FPDF (generación de documentos).

---

## Instrucciones de Instalación y Ejecución

1.  Abrir una terminal en el directorio raíz del proyecto y crea un entorno virtual utilizando el comando `python -m venv venv`.
2.  Activar el entorno virtual e instala las dependencias necesarias ejecutando `pip install flask flask-sqlalchemy fpdf werkzeug`.
3.  Inicializar la base de datos y carga la información de prueba ejecutando el script de configuración con `python init_db.py`.
4.  Iniciar el servidor de desarrollo mediante el comando `python app.py` y accede a la dirección `http://127.0.0.1:5000/` en tu navegador web.

> **Credenciales de Prueba Preconfiguradas:**
> *   **Administrador:** admintest@tiendaelec.com | Clave: admin123
> *   **Cliente:** clientetest@tiendaelec.com | Clave: cliente123