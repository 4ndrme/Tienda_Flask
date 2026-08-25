from app import app
from models import db, ProductoFisico, ProductoDigital, ProductoPerecible, Usuario

with app.app_context():
    print("Creando tablas...")
    db.drop_all()   
    db.create_all()
    print("Tablas creadas.")

# usuarios de prueba 
    admin = Usuario(nombre="Admin Principal", email="admintest@tiendaelec.com", rol="admin")
    admin.set_password("admin123")

    cliente = Usuario(nombre="Cliente Demo", email="clientetest@tiendaelec.com", rol="cliente")
    cliente.set_password("cliente123")

    db.session.add_all([admin, cliente])

    # productos de prueba
    p1 = ProductoFisico(
        codigo="FIS001", nombre="Audífonos Bluetooth", precio_base=25.00,
        stock=40, peso_kg=0.3, costo_envio_por_kg=2.50,
        descripcion="Audífonos inalámbricos over-ear con cancelación de ruido activa, sonido de alta fidelidad y batería de hasta 30 horas de reproducción continua. Perfectos para trabajar o viajar."
    )
    p2 = ProductoDigital(
        codigo="DIG001", nombre="Curso de Python Avanzado", precio_base=40.00,
        stock=999, licencia="personal",
        descripcion="Domina el desarrollo web, la creación de APIs y el análisis de datos con este curso intensivo de Python. Incluye más de 50 horas de video y proyectos reales."
    )
    p3 = ProductoPerecible(
        codigo="PER001", nombre="Caja de fresas orgánicas", precio_base=8.00,
        stock=15, dias_para_vencer=2,
        descripcion="Fresas 100% orgánicas cultivadas sin pesticidas. Cosechadas el mismo día del envío para garantizar la máxima frescura y dulzor."
    )

    db.session.add_all([p1, p2, p3])
    db.session.commit()

    print("Usuarios y productos de prueba insertados.")
    print("\nCredenciales de prueba actualizadas:")
    print("  Admin   → admintest@tiendaelec.com   / admin123")
    print("  Cliente → clientetest@tiendaelec.com / cliente123")