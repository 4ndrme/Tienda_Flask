import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
from config import Config
from models import db, Producto, ProductoDigital, ProductoFisico, ProductoPerecible, Usuario
from permisos import requiere_autenticacion, requiere_admin
from fpdf import FPDF
import io
from flask import send_file

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

# Configuración de imágenes
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
app.config['UPLOAD_FOLDER'] = 'static/uploads'

def procesar_imagen(archivo_request):
    """Verifica y guarda la imagen, retorna el nombre seguro."""
    if archivo_request and '.' in archivo_request.filename:
        ext = archivo_request.filename.rsplit('.', 1)[1].lower()
        if ext in ALLOWED_EXTENSIONS:
            nombre_seguro = secure_filename(archivo_request.filename)
            archivo_request.save(os.path.join(app.config['UPLOAD_FOLDER'], nombre_seguro))
            return nombre_seguro
    return 'sin_imagen.png'

@app.route("/")
def inicio():
    productos = Producto.query.filter_by(activo=True).all()
    return render_template("index.html", productos=productos)

@app.route("/producto/<int:producto_id>")
def detalle_product(producto_id):
    producto = Producto.query.get_or_404(producto_id)
    return render_template("detalle.html", producto=producto)

@app.route("/productos/nuevo/fisico", methods=["GET", "POST"])
@requiere_admin
def nuevo_producto_fisico():
    if request.method == "POST":
        try:
            nombre_img = procesar_imagen(request.files.get('imagen'))
            
            producto = ProductoFisico(
                codigo=request.form["codigo"],
                nombre=request.form["nombre"],
                descripcion=request.form.get("descripcion", ""),
                precio_base=float(request.form["precio_base"]),
                stock=int(request.form["stock"]),
                peso_kg=float(request.form["peso_kg"]),
                costo_envio_por_kg=float(request.form["costo_envio_por_kg"]),
                imagen=nombre_img
            )

            db.session.add(producto)
            db.session.commit()
            flash(f"Producto físico '{producto.nombre}' agregado correctamente.", "success")
            return redirect(url_for("inicio"))
        except ValueError:
            flash("Revisa que los campos numéricos tengan valores válidos.", "danger")
        except Exception:
            db.session.rollback()
            flash("Ocurrió un error. Verifica que el código no esté repetido.", "danger")

    return render_template("nuevo_fisico.html")

@app.route("/productos/nuevo/digital", methods=["GET", "POST"])
@requiere_admin
def nuevo_producto_digital():
    if request.method == "POST":
        try:
            nombre_img = procesar_imagen(request.files.get('imagen'))
            
            producto = ProductoDigital(
                codigo=request.form["codigo"],
                nombre=request.form["nombre"],
                descripcion=request.form.get("descripcion", ""),
                precio_base=float(request.form["precio_base"]),
                stock=int(request.form["stock"]),
                licencia=request.form["licencia"],
                imagen=nombre_img
            )
            db.session.add(producto)
            db.session.commit()
            flash(f"Producto digital '{producto.nombre}' creado correctamente.", "success")
            return redirect(url_for("inicio"))
        except ValueError:
            flash("Revisa que los campos numéricos tengan valores válidos.", "danger")
        except Exception:
            db.session.rollback()
            flash("Ocurrió un error. Verifica que el código no esté repetido.", "danger")

    return render_template("nuevo_digital.html")

@app.route("/productos/nuevo/perecible", methods=["GET", "POST"])
@requiere_admin
def nuevo_producto_perecible():
    if request.method == "POST":
        try:
            nombre_img = procesar_imagen(request.files.get('imagen'))
            
            producto = ProductoPerecible(
                codigo=request.form["codigo"],
                nombre=request.form["nombre"],
                descripcion=request.form.get("descripcion", ""),
                precio_base=float(request.form["precio_base"]),
                stock=int(request.form["stock"]),
                dias_para_vencer=int(request.form["dias_para_vencer"]),
                imagen=nombre_img
            )
            db.session.add(producto)
            db.session.commit()
            flash(f"Producto perecible '{producto.nombre}' creado correctamente.", "success")
            return redirect(url_for("inicio"))
        except ValueError:
            flash("Revisa que los campos numéricos tengan valores válidos.", "danger")
        except Exception:
            db.session.rollback()
            flash("Ocurrió un error. Verifica que el código no esté repetido.", "danger")

    return render_template("nuevo_perecible.html")

@app.route("/producto/<int:producto_id>/editar", methods=["GET", "POST"])
@requiere_admin
def editar_producto(producto_id):
    producto = Producto.query.get_or_404(producto_id)

    if request.method == "POST":
        try:
            producto.nombre = request.form["nombre"]
            producto.precio_base = float(request.form["precio_base"])
            producto.stock = int(request.form["stock"])
            producto.descripcion = request.form.get("descripcion", "")
            
            imagen = request.files.get('imagen')
            if imagen and imagen.filename:
                producto.imagen = procesar_imagen(imagen)

            db.session.commit()
            flash(f"Producto {producto.nombre} actualizado correctamente.", "success")
            return redirect(url_for("detalle_product", producto_id=producto.id))
        except ValueError:
            flash("Revisa que los campos sean válidos.", "danger")
            
    return render_template("editar.html", producto=producto)

@app.route("/productos/<int:producto_id>/eliminar", methods=["POST"])
@requiere_admin
def eliminar_producto(producto_id):
    producto = Producto.query.get_or_404(producto_id)
    producto.activo = False
    db.session.commit()
    flash(f"Producto '{producto.nombre}' desactivado del catálogo.", "success")
    return redirect(url_for("inicio"))

@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        email = request.form["email"].strip().lower()

        if Usuario.query.filter_by(email=email).first():
            flash("Ya existe una cuenta con ese correo.", "danger")
            return render_template("registro.html")

        usuario = Usuario(
            nombre=request.form["nombre"],
            email=email,
            rol="cliente",
        )
        usuario.set_password(request.form["password"])
        db.session.add(usuario)
        db.session.commit()

        flash("Cuenta creada correctamente. Ya puedes iniciar sesión.", "success")
        return redirect(url_for("login"))

    return render_template("registro.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        usuario = Usuario.query.filter_by(email=email).first()

        if usuario and usuario.check_password(password):
            session["usuario_id"] = usuario.id
            session["usuario_nombre"] = usuario.nombre
            session["usuario_rol"] = usuario.rol
            flash(f"¡Bienvenido, {usuario.nombre}!", "success")
            return redirect(url_for("inicio"))
        else:
            flash("Correo o contraseña incorrectos.", "danger")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("inicio"))

# LOGICA PARA EL CARRITO

@app.route('/mi-carrito/agregar/<int:producto_id>', methods=['POST'])
@requiere_autenticacion
def agregar_al_carrito(producto_id):
    producto = Producto.query.get_or_404(producto_id)
    cesta = session.get('cesta', {})
    id_str = str(producto_id)
    
    if id_str in cesta:
        cesta[id_str] += 1
    else:
        cesta[id_str] = 1
        
    session['cesta'] = cesta
    flash(f"Agregaste '{producto.nombre}' a tu carrito.", 'success')
    return redirect(request.referrer or url_for('inicio'))

@app.route('/mi-carrito')
@requiere_autenticacion
def ver_carrito():
    cesta = session.get('cesta', {})
    items_carrito = []
    total_pagar = 0.0
    
    for id_prod, cantidad in cesta.items():
        producto = Producto.query.get(int(id_prod))
        if producto:
            subtotal = producto.precio_final() * cantidad
            total_pagar += subtotal
            items_carrito.append({
                'producto': producto, 
                'cantidad': cantidad, 
                'subtotal': subtotal
            })
            
    return render_template('carrito.html', items=items_carrito, total=total_pagar)

@app.route('/mi-carrito/remover/<int:producto_id>', methods=['POST'])
@requiere_autenticacion
def remover_del_carrito(producto_id):
    cesta = session.get('cesta', {})
    id_str = str(producto_id)
    
    if id_str in cesta:
        cesta.pop(id_str)
        session['cesta'] = cesta
        flash('Producto retirado de la cesta.', 'info')
        
    return redirect(url_for('ver_carrito'))

@app.route('/checkout', methods=['POST'])
@requiere_autenticacion
def checkout():
    cesta = session.get('cesta', {})
    if not cesta:
        flash("Tu carrito está vacío.", "warning")
        return redirect(url_for('ver_carrito'))

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    
    pdf.cell(190, 10, txt="Factura Comercial - TiendaTech", ln=True, align='C')
    pdf.set_font("Arial", size=12)
    pdf.cell(190, 10, txt=f"Cliente: {session.get('usuario_nombre')}", ln=True, align='L')
    pdf.ln(10)

    pdf.set_font("Arial", 'B', 12)
    pdf.cell(90, 10, "Producto", 1)
    pdf.cell(40, 10, "Cantidad", 1)
    pdf.cell(60, 10, "Subtotal", 1)
    pdf.ln()

    total = 0
    pdf.set_font("Arial", size=12)
    
    for id_prod, cantidad in cesta.items():
        producto = Producto.query.get(int(id_prod))
        
        if producto:

            if producto.stock < cantidad:
                flash(f"Stock insuficiente para '{producto.nombre}'. Solo quedan {producto.stock} unidades disponibles.", "danger")
                return redirect(url_for('ver_carrito'))
            
            producto.stock -= cantidad
            
            subtotal = producto.precio_final() * cantidad
            total += subtotal
            
            nombre_limpio = producto.nombre.encode('latin-1', 'replace').decode('latin-1')
            pdf.cell(90, 10, nombre_limpio, 1)
            pdf.cell(40, 10, str(cantidad), 1)
            pdf.cell(60, 10, f"${subtotal:.2f}", 1)
            pdf.ln()

    pdf.ln(5)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(190, 10, txt=f"TOTAL PAGADO: ${total:.2f}", ln=True, align='R')

    db.session.commit()
    
    session.pop('cesta', None)

    pdf_bytes = pdf.output(dest='S').encode('latin1')
    buffer = io.BytesIO(pdf_bytes)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="factura_tiendatech.pdf",
        mimetype="application/pdf"
    )

if __name__ == "__main__":
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'static/uploads'), exist_ok=True)
    app.run(debug=True)