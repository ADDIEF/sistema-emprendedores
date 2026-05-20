# ANÁLISIS COMPLETO DE PANTALLAS - SISTEMA PARA EMPRENDEDORES

## Descripción General del Sistema

El Sistema para Emprendedores es una aplicación web desarrollada para la **gestión integral de ventas e inventario** destinada a pequeños emprendedores y comerciantes. La aplicación proporciona un panel de control centralizado, gestión de inventario, administración de clientes y generación de reportes de ventas.

---

## ARQUITECTURA DE PANTALLAS

El sistema está compuesto por **6 pantallas principales** distribuidas en 2 archivos HTML:

### Distribución de Archivos
- **login.html**: Pantalla de autenticación (2 secciones)
- **index.html**: Dashboard y módulos operativos (5 secciones)

---

## PANTALLA 1: AUTENTICACIÓN DEL SISTEMA

### Información General
- **Nombre de Pantalla**: Pantalla de Autenticación
- **Ubicación del Archivo**: `login.html`
- **Propósito**: Pantalla de entrada al sistema con dos opciones: iniciar sesión o crear nueva cuenta

### Secciones de la Pantalla

#### Iniciar Sesión
- **Descripción**: Sección 1 de la pantalla de autenticación
- **Elementos**:
  - Campo de correo electrónico
  - Campo de contraseña
  - Botón Ingresar

#### Registrarse
- **Descripción**: Sección 2 de la pantalla de autenticación
- **Elementos**:
  - Campo nombre
  - Campo apellido paterno
  - Campo apellido materno
  - Campo celular
  - Campo correo electrónico
  - Campo nombre de tienda
  - Campo slug catálogo
  - Campo contraseña
  - Campo confirmar contraseña
  - Botón Crear Cuenta

## PANTALLA 2: DASHBOARD

### Información General
- **Nombre de Pantalla**: Pantalla de inicio / Dashboard
- **Ubicación del Archivo**: `index.html (sección dashboard)`
- **Propósito**: Resumen general del sistema con indicadores clave y información importante de un vistazo

### Elementos de la Pantalla
- Contador de alertas
- Contador de productos
- Ventas del día
- Contenedor de alertas de vencimiento

## PANTALLA 3: PRODUCTOS

### Información General
- **Nombre de Pantalla**: Gestión de Productos
- **Ubicación del Archivo**: `index.html (sección productos)`
- **Propósito**: Pantalla para crear, listar, editar y eliminar productos del inventario

### Elementos de la Pantalla
- Tabla de productos
- Botón Agregar Producto
- Modal de formulario (productoModal)
- Formulario con campos: nombre, descripción, precio, cantidad, etc.
- Opciones de editar y eliminar productos
- Contador de productos

## PANTALLA 4: CLIENTES

### Información General
- **Nombre de Pantalla**: Gestión de Clientes
- **Ubicación del Archivo**: `index.html (sección clientes)`
- **Propósito**: Pantalla para crear, listar, editar y eliminar información de clientes

### Elementos de la Pantalla
- Tabla de clientes
- Botón Agregar Cliente
- Modal de formulario (clienteModal)
- Formulario con campos: nombre, correo, teléfono, dirección, etc.
- Opciones de editar y eliminar clientes
- Contador de clientes registrados

## PANTALLA 5: VENTAS

### Información General
- **Nombre de Pantalla**: Registro de Ventas
- **Ubicación del Archivo**: `index.html (sección ventas)`
- **Propósito**: Pantalla para registrar nuevas ventas, visualizar historial y detalles de transacciones

### Elementos de la Pantalla
- Tabla de ventas
- Botón Nueva Venta
- Modal de formulario (ventaModal)
- Formulario con campos: cliente, producto, cantidad, precio, etc.
- Modal de detalles de venta (detalleVentaModal)
- Opción para agregar detalles de venta
- Tabla de detalles de venta

## PANTALLA 6: REPORTES

### Información General
- **Nombre de Pantalla**: Generación de Reportes
- **Ubicación del Archivo**: `index.html (sección reportes)`
- **Propósito**: Pantalla para generar reportes de ventas con filtros y exportar datos a diferentes formatos

### Elementos de la Pantalla
- Selector de fecha inicial
- Selector de fecha final
- Botón Generar Reporte
- Botón Exportar PDF
- Botón Exportar Excel
- Contenedor de resultados de reporte
- Tabla con datos del reporte

## FUNCIONALIDADES ADICIONALES DEL SISTEMA

### Alertas de Vencimiento
- **Ubicación**: Visible en el Dashboard
- **Descripción**: Sistema automático que alerta sobre productos próximos a vencerse
- **Impacto**: Ayuda a prevenir pérdidas de inventario por expiración

### Sistema de Ofertas
- **Ubicación**: Integrado en la gestión de productos
- **Descripción**: Permite crear y gestionar ofertas y promociones
- **Impacto**: Facilita campañas de marketing y gestión de precios especiales

### Exportación de Datos
- **Formatos Soportados**: PDF, Excel
- **Ubicación**: Pantalla de Reportes
- **Descripción**: Capacidad de exportar datos de reportes en múltiples formatos
- **Impacto**: Facilita análisis externos y compartición de información

### Barra de Navegación
- **Ubicación**: Parte superior de cada pantalla (en index.html)
- **Elementos**: Enlaces de navegación entre secciones y botón de cerrar sesión
- **Descripción**: Permite navegación fluida entre módulos del sistema

---

## DIAGRAMA DE NAVEGACIÓN

```
┌─────────────────────────────────────────┐
│  SISTEMA PARA EMPRENDEDORES             │
│  Gestión de Ventas e Inventario         │
└──────────────────┬──────────────────────┘
                   │
          ┌────────┴──────────┐
          │                   │
    ┌─────▼──────┐    ┌──────▼─────┐
    │ LOGIN.HTML │    │ INDEX.HTML  │
    └────────────┘    └──────┬──────┘
          │                  │
    ┌─────┴──────┐          │
    │            │          │
    ├─ Iniciar   │    ┌─────┴──────────────────────┐
    │  Sesión    │    │                            │
    │            │    ├─ Dashboard                │
    └─ Registrarse      ├─ Productos               │
                        ├─ Clientes                │
                        ├─ Ventas                  │
                        └─ Reportes                │
```

---

## MATRIZ DE CARACTERÍSTICAS POR PANTALLA

| Pantalla | Tipo | CRUD | Tablas | Formularios | Modales | Reportes |
|----------|------|------|--------|-------------|---------|----------|
| Autenticación | Seguridad | No | No | 2 | No | No |
| Dashboard | Resumen | No | No | No | No | No |
| Productos | Gestión | ✓ | ✓ | 1 | ✓ | No |
| Clientes | Gestión | ✓ | ✓ | 1 | ✓ | No |
| Ventas | Gestión | ✓ | ✓ | 2 | ✓ | Parcial |
| Reportes | Análisis | No | ✓ | 1 | No | ✓ |

---

## FLUJO DE USUARIO TÍPICO

1. **Acceso al Sistema**
   - Usuario ingresa a `login.html`
   - Elige entre "Iniciar Sesión" (usuario existente) o "Registrarse" (nuevo usuario)

2. **Registro de Nuevo Emprendedor** (si aplica)
   - Completa formulario con datos personales y de tienda
   - Sistema valida y crea cuenta

3. **Ingreso al Dashboard**
   - Se redirige a `index.html`
   - Visualiza panel principal con indicadores clave

4. **Operaciones Típicas**
   - Navega entre módulos (Productos, Clientes, Ventas)
   - Realiza operaciones CRUD según necesite
   - Genera reportes periódicamente

5. **Exportación y Cierre**
   - Exporta datos a PDF/Excel si necesita
   - Cierra sesión desde la barra de navegación

---

## TECNOLOGÍAS UTILIZADAS

### Frontend
- **HTML5**: Estructura de páginas
- **Bootstrap 5.3**: Framework CSS responsive
- **Bootstrap Icons**: Iconografía
- **CSS personalizado**: Estilos adicionales

### JavaScript
- **app.js**: Lógica principal de la aplicación (26.9 KB)
- **api.js**: Consumo de API backend (3.8 KB)
- Funcionalidades incluidas: Gestión de modales, validación de formularios, manejo de eventos

### Backend (Django)
- Sistema de autenticación
- API REST para gestión de datos
- Modelos para: Usuarios, Productos, Clientes, Ventas

---

## CONCLUSIÓN

El Sistema para Emprendedores es una aplicación completa y funcional que cubre los requisitos esenciales para la gestión de un negocio pequeño o mediano. Las 6 pantallas principales (Autenticación, Dashboard, Productos, Clientes, Ventas y Reportes) proporcionan una cobertura integral de procesos de negocio, desde la autenticación del usuario hasta la generación de análisis de ventas.

La arquitectura del sistema permite a los emprendedores:
- ✓ Gestionar inventario de productos
- ✓ Administrar base de clientes
- ✓ Registrar transacciones de venta
- ✓ Generar reportes de desempeño
- ✓ Exportar datos para análisis externo
- ✓ Recibir alertas sobre problemas operacionales

