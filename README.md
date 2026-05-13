# Sistema de Gestión para Emprendedores ---------- RESUMEN rapido

## Instrucciones para despliegue rápido:

1. **Clonar el repositorio:** `git clone [URL-DE-TU-REPOSITORIO]`
2. **Backend (Django):**
   - Crear entorno virtual: `python -m venv venv`
   - Activar entorno: `venv\Scripts\activate` (en Windows)
   - Instalar librerías: `pip install -r requirements.txt`
   - Crear base de datos: `python manage.py migrate`
   - Crear administrador: `python manage.py createsuperuser`
   - Iniciar servidor: `python manage.py runserver`
3. **Frontend:**
   - Abrir `index.html` en el navegador.



# 📊 Sistema de Gestión de Ventas e Inventario ----------------------

Sistema web completo para emprendedores de La Paz, Bolivia. Gestión integral de productos, clientes, ventas e inventario con cálculo automático de Punto de Reorden (ROP).

## 🚀 Inicio Rápido


### Requisitos Previos
- Python 3.10+


### Instalación del Backend

1. **Navega a la carpeta backend**
   ```bash
   cd backend
   ```

2. **Crea virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

3. **Instala dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configura el archivo .env**
   ```
   DEBUG=True
   DB_ENGINE=django.db.backends.postgresql
   DB_NAME=db_emprendedor
   DB_USER=postgre
   DB_PASSWORD=tu_contraseña
   DB_HOST=localhost
   DB_PORT=5432
   ```

5. **Aplica las migraciones**
   ```bash
   python manage.py migrate
   ```

6. **Crea superusuario (opcional)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Inicia el servidor**
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

### Instalación del Frontend

1. **Navega a la carpeta frontend**
   ```bash
   cd frontend
   ```

2. **Inicia el servidor**
   ```bash
   python server.py
   ```
   o usa Python http.server:
   ```bash
   python -m http.server 3000
   ```

3. **Abre en tu navegador**
   ```
   http://localhost:3000
   ```

## 📋 Requisitos Implementados

### Requisitos Funcionales (RF)

✅ **RF-01**: Autenticación (Registro/Login con JWT)
- Endpoints: `/api/auth/register/` y `/api/auth/login/`
- Token-based authentication

✅ **RF-02**: Gestión de Productos
- CRUD completo de productos
- Categorías: Ropa, Accesorios, Alimentos, Cosméticos, Otros
- Palabras clave asociadas
- Endpoint: `/api/productos/`

✅ **RF-03**: Gestión de Clientes
- Registro de clientes con WhatsApp, ubicación (Departamento/Ciudad)
- CRUD completo
- Endpoint: `/api/clientes/`

✅ **RF-04**: Registro de Ventas
- Crear ventas multi-producto
- Descuento automático de inventario en tiempo real
- Cálculo automático de IVA (13%)
- Endpoint: `/api/ventas/`

✅ **RF-05**: Cálculo de Punto de Reorden (ROP)
- Fórmula: `ROP = (D * TE) + SS`
  - D: Demanda diaria (del histórico)
  - TE: Lead time del proveedor (días)
  - SS: Stock de seguridad
- Alertas visuales cuando stock ≤ ROP
- Recalcuelo automático tras cada venta
- Endpoint: `/api/productos/alertas/`

✅ **RF-06**: Dashboard con Ofertas del Día
- Identifica productos de baja rotación (Zero-Waste)
- Sugiere descuentos automáticos
- Banner dinámico en dashboard
- Endpoint: `/api/productos/baja_rotacion/`

✅ **RF-07**: Actualización de Estado de Pedidos
- Estados: Recibido → En preparación → Enviado → Entregado
- Endpoint: `/api/ventas/{id}/actualizar_estado/`

✅ **RF-08**: Reportes Exportables
- Resumen de período (fechas)
- Totales con desglose de IVA
- Productos más vendidos
- Clientes frecuentes
- Análisis por red social
- Endpoint: `/api/ventas/resumen_periodo/`

### Requisitos No Funcionales (NFR)

✅ **Exactitud**: ROP e inventario en < 2 segundos
- Cálculos optimizados en DB con índices
- Queries agregadas eficientes

✅ **Fiabilidad**: Recuperación en < 5 segundos
- Django ORM maneja transacciones automáticamente
- Logs detallados en stderr

✅ **Usabilidad**: Flujo login → Producto en < 3 minutos
- UI intuitiva con Bootstrap 5
- Modales contextuales para cada acción

✅ **Eficiencia**: Reportes en < 4 segundos
- Optimización de queries con select_related/prefetch_related

✅ **Mantenibilidad**: Logs en < 60 segundos
- Python logging integrado
- Trazabilidad completa de errores

✅ **Portabilidad**: Responsive en < 2 segundos
- Bootstrap 5 responsive grid
- CSS mobile-first

### Requisitos del Dominio (Bolivia)

✅ **Precisión Monetaria**
- 2 decimales obligatorios en DECIMAL(10,2)
- Validación en serializers

✅ **Normativa Tributaria**
- IVA desglosado al 13% (Ley N° 843)
- Campo iva separado en VENTA

✅ **Protección de Datos**
- WhatsApp único por cliente (Ley N° 164)
- UNIQUE constraint en DB

✅ **Ajuste Estacional**
- Lead time ajustable por producto
- Safety stock personalizable

✅ **Margen de Sostenibilidad**
- Bloquea ventas: precio < costo
- Validación en InventoryService

✅ **Control Sanitario**
- Lote y Fecha Vencimiento obligatorios para alimentos/cosméticos
- Validación en producto creation

✅ **Plazos de Devolución**
- Cálculo de 7 días desde fecha venta
- Función: `calcular_plazo_devolucion()`

## 🏗️ Arquitectura

```
sistemaEmprendedores/
├── backend/
│   ├── config/           # Configuración Django
│   ├── api/
│   │   ├── models.py     # ORM (Emprendedor, Producto, Venta, etc)
│   │   ├── serializers.py # DRF Serializers
│   │   ├── views.py      # ViewSets y APIViews
│   │   ├── services.py   # Lógica de negocio (ROP, validaciones)
│   │   ├── urls.py       # Rutas API REST
│   │   └── admin.py      # Django Admin
│   ├── manage.py         # CLI Django
│   ├── requirements.txt  # Dependencias
│   └── .env             # Variables de entorno
│
├── frontend/
│   ├── index.html       # Dashboard principal
│   ├── login.html       # Página de autenticación
│   ├── js/
│   │   ├── api.js       # Cliente HTTP para API
│   │   └── app.js       # Lógica de UI
│   ├── css/
│   │   └── styles.css   # Estilos personalizados
│   └── server.py        # Servidor HTTP simple
│
└── db/
    └── db_emprendedor.sql # Schema PostgreSQL
```

## 📊 Modelo de Datos

**Tablas Principales:**
- `EMPRENDEDOR`: Usuario del sistema
- `CLIENTE`: Clientes del emprendedor
- `PRODUCTO`: Inventario con ROP dinámico
- `VENTA`: Transacciones de venta
- `DETALLE_VENTA`: Items de cada venta
- `PALABRA_CLAVE`: Tags para productos
- `PRODUCTO_PALABRA`: Relación N:M

**Índices Críticos:**
- `idx_producto_categoria`
- `idx_venta_fecha`
- `idx_cliente_whatsapp`

## 🔧 API Endpoints

### Autenticación
```
POST   /api/auth/register/        # Registro
POST   /api/auth/login/           # Login
```

### Productos
```
GET    /api/productos/            # Listar
POST   /api/productos/            # Crear
PATCH  /api/productos/{id}/       # Actualizar
DELETE /api/productos/{id}/       # Eliminar
GET    /api/productos/alertas/    # Alertas ROP
GET    /api/productos/baja_rotacion/  # Para ofertas
GET    /api/productos/{id}/rop_info/  # Info ROP detallada
```

### Clientes
```
GET    /api/clientes/             # Listar
POST   /api/clientes/             # Crear
PATCH  /api/clientes/{id}/        # Actualizar
DELETE /api/clientes/{id}/        # Eliminar
```

### Ventas
```
GET    /api/ventas/               # Listar
POST   /api/ventas/               # Crear (con detalles)
PATCH  /api/ventas/{id}/actualizar_estado/  # Cambiar estado
GET    /api/ventas/resumen_periodo/  # Reportes
```

## 🎓 Modelo Matemático: ROP

```
ROP = (D × TE) + SS

Donde:
  D  = Demanda diaria promedio = Total_vendidas_últimos_30_días / 30
  TE = Lead Time = Días entrega proveedor
  SS = Stock Seguridad = D × 20% (configurable)

Ejemplo:
  Producto: Remeras
  D  = 5 unidades/día (150 en 30 días)
  TE = 7 días
  SS = 5 × 0.20 = 1 unidad
  ROP = (5 × 7) + 1 = 36 unidades
  
  → Alerta cuando stock ≤ 36
```

## 🧪 Testing

### Test de API
```bash
# Registrar
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"test123","nombreEmp":"Juan",...}'

# Login
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"test123"}'
```

### Django Admin
```
http://localhost:8000/admin
Usuario: admin
Contraseña: admin123
```

## 📝 Notas Importantes

1. **PostgreSQL Local**: Asegúrate que PostgreSQL esté corriendo en `localhost:5432`
2. **CORS**: Habilitado en `localhost:3000` para frontend local
3. **Token Auth**: Válido por sesión (almacenado en localStorage)
4. **IVA**: Siempre 13% según Ley N° 843 (configurable en .env)
5. **Lead Time**: Default 7 días (ajustable por producto)

## 🚀 Próximos Pasos

- [ ] Exportar reportes a PDF/Excel
- [ ] Integración con APIs de WhatsApp
- [ ] Gráficos de ventas en tiempo real
- [ ] Gestión de proveedores
- [ ] Sincronización con redes sociales
- [ ] Modo offline con sincronización

## 📞 Soporte

Para reportar bugs o sugerencias, contacta al equipo de desarrollo.

---

**Versión**: 1.0.0  
**Última actualización**: Mayo 2026  
**Licencia**: MIT
# sistemaEmprendedores
