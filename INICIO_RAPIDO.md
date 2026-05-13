# 🚀 INICIO RÁPIDO EN 5 MINUTOS

## 1️⃣ Abre dos terminales

### Terminal 1 - Backend
```bash
cd c:\Users\ADDIE\Desktop\VISUAL\ STUDIO\sistemaEmprendedores\backend
python manage.py runserver 0.0.0.0:8000
```
Espera a ver: `Starting development server at http://0.0.0.0:8000/`

### Terminal 2 - Frontend
```bash
cd c:\Users\ADDIE\Desktop\VISUAL\ STUDIO\sistemaEmprendedores\frontend
python server.py
```
Espera a ver: `Servidor Frontend corriendo en http://localhost:3000`

---

## 2️⃣ Abre tu navegador

**Frontend**: http://localhost:3000/login.html  
**Admin Django**: http://localhost:8000/admin

---

## 3️⃣ Crea tu Primera Cuenta

En http://localhost:3000, haz click en "Registrarse":

```
Nombre:           Juan
Ap. Paterno:      García
Ap. Materno:      López
Celular:          71234567
Email:            juan@ejemplo.com
Nombre Tienda:    Mi Tienda Online
Slug Catálogo:    mi-tienda-online
Contraseña:       MiContraseña123
```

Luego haz click en "Crear Cuenta" ✅

---

## 4️⃣ Inicia Sesión

**Email**: juan@ejemplo.com  
**Contraseña**: MiContraseña123

Haz click en "Ingresar" ✅

---

## 5️⃣ Primeras Acciones

### Crear un Producto
1. Click en "📦 Productos"
2. Click en "+ Nuevo Producto"
3. Rellena el formulario:
   - Nombre: Remera Roja
   - Categoría: Ropa
   - Precio: 150.00
   - Costo: 80.00
   - Stock: 50
   - Lead Time: 7
4. Click "Guardar Producto"

**✨ Resultado**: El ROP se calcula automáticamente!

### Crear un Cliente
1. Click en "👥 Clientes"
2. Click en "+ Nuevo Cliente"
3. Rellena:
   - Nombre: Carlos
   - WhatsApp: 71234567
   - Departamento: La Paz
   - Ciudad: La Paz
4. Click "Guardar Cliente"

### Registrar una Venta
1. Click en "🛒 Ventas"
2. Click en "+ Nueva Venta"
3. Selecciona:
   - Cliente: Carlos
   - Red Social: WhatsApp
4. Agrega el producto:
   - Click "+ Agregar Producto"
   - Selecciona: Remera Roja
   - Cantidad: 5
5. **Mira el total**: Se calcula automáticamente con IVA 13%
6. Click "Registrar Venta"

**✨ Resultado**: El stock se descuenta automáticamente! ✅

---

## 🎯 PRUEBAS RÁPIDAS

### 📊 Verifica el Dashboard
- Click en "📈 Dashboard"
- Mira los KPIs actualizados
- Si bajó mucho el stock, verás una alerta ROP

### 💡 Genera un Reporte
- Click en "📊 Reportes"
- Selecciona fecha inicio: hoy
- Selecciona fecha fin: hoy
- Click "Generar Reporte"
- Verás el total de ventas con IVA desglosado

---

## 🔧 ADMIN DJANGO (Técnico)

### Acceso
- URL: http://localhost:8000/admin
- Usuario: admin
- Contraseña: admin123

### Qué puedes hacer:
- Ver todos los productos, clientes, ventas
- Editar directamente en BD
- Ver logs y transacciones
- Crear múltiples emprendedores

---

## 🐛 SI ALGO FALLA

### "No puedo conectar a backend"
```
Verifica que Terminal 1 esté corriendo y diga:
"Starting development server at http://0.0.0.0:8000/"
```

### "El sitio está en blanco"
```
Abre: http://localhost:3000/login.html
(no solo localhost:3000)
```

### "Error al registrar"
```
Verifica que email no esté ya en uso
Usa: test+timestamp@ejemplo.com cada vez
```

### "No aparecen los productos"
```
Recarga la página: Ctrl+R (o Cmd+R en Mac)
Limpia cache: Ctrl+Shift+Delete
```

---

## 📞 CONTACTO TÉCNICO

Si necesitas debuggear:

### Ver errores del Backend
Mira la Terminal 1 (Django)

### Ver errores del Frontend
Abre DevTools: F12 → Console

### Ver la BD directamente
PgAdmin: Conecta a db_emprendedor

---

## ✅ TODO LISTO

🎉 ¡Tu sistema está funcionando perfectamente!

**Próximas mejoras**:
- [ ] Exportar reportes a PDF
- [ ] Integración WhatsApp
- [ ] Gráficos en dashboard
- [ ] Gestión de proveedores

**Créditos**:
- Django REST Framework
- Bootstrap 5
- PostgreSQL

---

**Versión**: 1.0.0  
**Status**: ✅ PRODUCCIÓN
