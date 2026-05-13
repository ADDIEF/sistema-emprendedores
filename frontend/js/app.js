// ==================== VERIFICAR AUTENTICACIÓN ====================

document.addEventListener('DOMContentLoaded', async () => {
    if (!authToken) {
        window.location.href = 'login.html';
        return;
    }

    // Cargar datos iniciales
    await loadDashboard();
    setupEventListeners();
});

// ==================== EVENT LISTENERS ====================

function setupEventListeners() {
    // Navegación
    document.querySelectorAll('[data-page]').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            changePage(e.target.getAttribute('data-page'));
        });
    });

    // Formularios
    document.getElementById('productoForm').addEventListener('submit', handleProductoSubmit);
    document.getElementById('clienteForm').addEventListener('submit', handleClienteSubmit);
    document.getElementById('ventaForm').addEventListener('submit', handleVentaSubmit);

    // Botones
    document.getElementById('logoutBtn').addEventListener('click', logout);
    document.getElementById('generarReporte').addEventListener('click', generarReporte);
    document.getElementById('exportarPDF').addEventListener('click', () => alert('PDF export - pronto'));
    document.getElementById('exportarExcel').addEventListener('click', () => alert('Excel export - pronto'));
    document.getElementById('addDetalle').addEventListener('click', addDetalleVenta);
}

// ==================== NAVEGACIÓN ====================

function changePage(page) {
    // Ocultar todas las páginas
    document.querySelectorAll('.page-content').forEach(p => p.style.display = 'none');

    // Mostrar página seleccionada
    document.getElementById(page).style.display = 'block';

    // Actualizar nav
    document.querySelectorAll('[data-page]').forEach(l => l.classList.remove('active'));
    document.querySelector(`[data-page="${page}"]`).classList.add('active');

    // Cargar datos según página
    if (page === 'productos') loadProductos();
    if (page === 'clientes') loadClientes();
    if (page === 'ventas') loadVentas();
}

// ==================== DASHBOARD ====================

async function loadDashboard() {
    try {
        const [productos, clientes, ventas, alertas, ofertas] = await Promise.all([
            getProductos(),
            getClientes(),
            getVentas(),
            getAlertasROP(),
            getProductosBajaRotacion()
        ]);

        // Actualizar contadores
        document.getElementById('productoCount').textContent = productos.count || 0;
        document.getElementById('clienteCount').textContent = clientes.count || 0;
        document.getElementById('alertCount').textContent = alertas.length || 0;

        // Ventas de hoy
        const hoy = new Date().toISOString().split('T')[0];
        const ventasHoy = ventas.results.filter(v => v.fechaVenta.startsWith(hoy));
        const totalHoy = ventasHoy.reduce((sum, v) => sum + parseFloat(v.total), 0);
        document.getElementById('ventasHoy').textContent = totalHoy.toFixed(2);

        // Mostrar alertas
        displayAlertas(alertas);
        displayOfertas(ofertas.productos || []);
    } catch (error) {
        console.error('Error cargando dashboard:', error);
    }
}

function displayAlertas(alertas) {
    const container = document.getElementById('alertasContainer');
    if (alertas.length === 0) {
        container.innerHTML = '<div class="alert alert-success">✓ No hay productos con stock bajo</div>';
        return;
    }

    let html = '<ul class="list-group">';
    alertas.forEach(alerta => {
        html += `
            <li class="list-group-item d-flex justify-content-between align-items-center">
                <div>
                    <strong>${alerta.producto.nombreProd}</strong> (${alerta.producto.categoria})<br>
                    Stock: <span class="badge bg-danger">${alerta.producto.stockActual}</span> 
                    ROP: ${alerta.rop}
                </div>
            </li>
        `;
    });
    html += '</ul>';
    container.innerHTML = html;
}

function displayOfertas(productos) {
    const container = document.getElementById('ofertasContainer');
    if (productos.length === 0) {
        container.innerHTML = '<div class="alert alert-info">No hay productos de baja rotación actualmente</div>';
        return;
    }

    let html = '<div class="row">';
    productos.slice(0, 4).forEach(prod => {
        const descuento = 20;
        const precioDescuentado = (prod.precio * (1 - descuento / 100)).toFixed(2);
        html += `
            <div class="col-md-6 mb-3">
                <div class="card border-warning">
                    <div class="card-body">
                        <h6 class="card-title">${prod.nombreProd}</h6>
                        <p class="mb-1"><del>Bs. ${parseFloat(prod.precio).toFixed(2)}</del></p>
                        <p class="text-success fs-5"><strong>Bs. ${precioDescuentado}</strong> (-${descuento}%)</p>
                        <small>${prod.categoria}</small>
                    </div>
                </div>
            </div>
        `;
    });
    html += '</div>';
    container.innerHTML = html;
}

// ==================== PRODUCTOS ====================
let idProductoEnEdicion = null; 

// Función para que funcionen los signos de interrogación
function activarAyuda() {
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    const tooltipList = [...tooltipTriggerList].map(el => new bootstrap.Tooltip(el));
}

// Ejecutar cuando la página cargue
document.addEventListener('DOMContentLoaded', activarAyuda);

// 1. CARGAR PRODUCTOS
async function loadProductos() {
    try {
        const data = await getProductos();
        const tbody = document.getElementById('productosBody');
        tbody.innerHTML = '';

        const productos = data.results || [];
        productos.forEach(prod => {
            const fila = document.createElement('tr');
            fila.innerHTML = `
                <td>${prod.nombreProd}</td>
                <td>${prod.categoria}</td>
                <td>Bs. ${parseFloat(prod.precio).toFixed(2)}</td>
                <td><span class="badge bg-info">${prod.stockActual}</span></td>
                <td>${prod.puntoReorden}</td>
                <td>
                    <button class="btn btn-sm btn-warning" onclick="editProducto(${prod.idProducto})">✏️</button>
                    <button class="btn btn-sm btn-danger" onclick="deleteProductoConfirm(${prod.idProducto})">🗑️</button>
                </td>
            `;
            tbody.appendChild(fila);
        });
    } catch (error) {
        console.error('Error cargando productos:', error);
        alert('Error al cargar productos');
    }
}

// 2. PREPARAR EL MODAL PARA EDITAR
async function editProducto(id) {
    try {
        const data = await getProductos();
        const productos = data.results || [];
        const producto = productos.find(p => p.idProducto === id);

        if (!producto) {
            alert('Producto no encontrado');
            return;
        }

        const form = document.getElementById('productoForm'); 
        form.elements['nombreProd'].value = producto.nombreProd;
        form.elements['categoria'].value = producto.categoria;
        form.elements['descripcion'].value = producto.descripcion || '';
        form.elements['precio'].value = producto.precio;
        form.elements['costoAdquisicion'].value = producto.costoAdquisicion;
        form.elements['stockActual'].value = producto.stockActual;
        form.elements['leadTime'].value = producto.leadTime;
        form.elements['lote'].value = producto.lote;
        
        if (producto.fechaVencimiento) {
            form.elements['fechaVencimiento'].value = producto.fechaVencimiento.split('T')[0]; 
        }

        idProductoEnEdicion = id;

        const modalElement = document.getElementById('productoModal');
        const modalInstance = bootstrap.Modal.getInstance(modalElement) || new bootstrap.Modal(modalElement);
        modalInstance.show();

    } catch (error) {
        console.error('Error al cargar el producto para editar:', error);
        alert('Error al cargar los datos del producto');
    }
}

// 3. GUARDAR (CREAR O ACTUALIZAR)
async function handleProductoSubmit(e) {
    e.preventDefault();
    const form = e.target;
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);

    try {
        if (idProductoEnEdicion) {
            // MODO EDICIÓN
            await updateProducto(idProductoEnEdicion, data); 
            alert('Producto actualizado exitosamente');
        } else {
            // MODO CREACIÓN
            await createProducto(data);
            alert('Producto creado exitosamente');
        }

        form.reset();
        idProductoEnEdicion = null; 
        
        const modalElement = document.getElementById('productoModal');
        const modalInstance = bootstrap.Modal.getInstance(modalElement);
        if (modalInstance) {
            modalInstance.hide();
        }
        
        await loadProductos();
        
        // Solo recarga el dashboard si la función existe
        if (typeof loadDashboard === 'function') {
            await loadDashboard();
        }
        
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

// 4. ELIMINAR
async function deleteProductoConfirm(id) {
    if (confirm('¿Eliminar este producto?')) {
        try {
            await deleteProducto(id);
            alert('Producto eliminado');
            await loadProductos();
            
            if (typeof loadDashboard === 'function') {
                await loadDashboard();
            }
        } catch (error) {
            alert('Error: ' + error.message);
        }
    }
}
// ==================== CLIENTES ====================
let idClienteEnEdicion = null; // Para saber si estamos creando o editando
async function loadClientes() {
    try {
        const data = await getClientes();
        const tbody = document.getElementById('clientesBody');
        tbody.innerHTML = '';

        const clientes = data.results || [];
        clientes.forEach(cliente => {
            const fila = document.createElement('tr');
            fila.innerHTML = `
                <td>${cliente.nombre}</td>
                <td>${cliente.whatsapp}</td>
                <td>${cliente.ciudad}</td>
                <td>${cliente.departamento}</td>
                <td>
                    <button class="btn btn-sm btn-warning" onclick="abrirModalEdicionCliente(${cliente.idCliente})">✏️</button>
                    <button class="btn btn-sm btn-danger" onclick="deleteClienteConfirm(${cliente.idCliente})">🗑️</button>
                </td>
            `;
            tbody.appendChild(fila);
        });

        // Llenar selector de clientes en ventas
        const select = document.getElementById('ventaCliente');
        select.innerHTML = '<option value="">Selecciona un cliente</option>';
        clientes.forEach(cliente => {
            const option = document.createElement('option');
            option.value = cliente.idCliente;
            option.textContent = `${cliente.nombre} (${cliente.whatsapp})`;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error cargando clientes:', error);
        alert('Error al cargar clientes');
    }
}

async function handleClienteSubmit(e) {
    e.preventDefault();
    const form = e.target;
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);

    try {
        // Mantenemos la relación con el emprendedor
        data.emprendedor = emprendedorId; 

        if (idClienteEnEdicion) {
            // LÓGICA DE EDICIÓN
            await updateCliente(idClienteEnEdicion, data);
            alert('Cliente actualizado exitosamente');
        } else {
            // LÓGICA DE CREACIÓN
            await createCliente(data);
            alert('Cliente creado exitosamente');
        }

        // --- Limpieza y cierre ---
        idClienteEnEdicion = null; // Súper importante resetear esto
        form.reset();
        
        // Cerramos el modal
        const modalElement = document.getElementById('clienteModal');
        const modalInstance = bootstrap.Modal.getInstance(modalElement);
        if (modalInstance) modalInstance.hide();

        // Recargamos los datos
        await loadClientes();
        if (typeof loadDashboard === 'function') await loadDashboard();

    } catch (error) {
        console.error('Error en el submit:', error);
        alert('Error: ' + error.message);
    }
}

async function deleteClienteConfirm(id) {
    if (confirm('¿Eliminar este cliente?')) {
        try {
            await deleteCliente(id);
            alert('Cliente eliminado');
            await loadClientes();
            await loadDashboard();
        } catch (error) {
            alert('Error: ' + error.message);
        }
    }
}

async function abrirModalEdicionCliente(id) {
    try {
        idClienteEnEdicion = id;
        const data = await getClientes(); // Traemos la lista
        const clientes = data.results || data; // Ajusta según si tu API usa .results
        const cliente = clientes.find(c => (c.idCliente || c.id) === id);

        if (cliente) {
            const form = document.getElementById('clienteForm');
            // Llenamos los campos del modal
            form.nombre.value = cliente.nombre;
            form.whatsapp.value = cliente.whatsapp;
            form.departamento.value = cliente.departamento;
            form.ciudad.value = cliente.ciudad;

            // Cambiamos el título del modal para que el usuario sepa que está editando
            document.querySelector('#clienteModal .modal-title').innerText = 'Editar Cliente';
            
            // Mostramos el modal de Bootstrap
            const modal = new bootstrap.Modal(document.getElementById('clienteModal'));
            modal.show();
        }
    } catch (error) {
        console.error('Error al cargar datos del cliente:', error);
        alert('No se pudieron cargar los datos del cliente');
    }
}

// ==================== VENTAS ====================


// 1. CARGAR VENTAS (Actualizado para mostrar el proceso de entrega)
async function loadVentas() {
    try {
        const data = await getVentas();
        const tbody = document.getElementById('ventasBody');
        tbody.innerHTML = '';

        const ventas = data.results || [];
        ventas.forEach(venta => {
            const fila = document.createElement('tr');
            
            // 🎨 Lógica de colores para Estado de Pedido
            let badgePedidoColor = 'bg-warning'; // Recibido
            if (venta.estadoPedido === 'PREPARACION' || venta.estadoPedido === 'En preparación') badgePedidoColor = 'bg-info';
            if (venta.estadoPedido === 'ENVIADO' || venta.estadoPedido === 'Enviado') badgePedidoColor = 'bg-primary';
            if (venta.estadoPedido === 'ENTREGADO' || venta.estadoPedido === 'Entregado') badgePedidoColor = 'bg-success';

            // 💰 Lógica de colores para Estado de Pago
            let badgePagoColor = (venta.estadoPago === 'PAGADO' || venta.estadoPago === 'Pagado') ? 'bg-success' : 'bg-danger';

            fila.innerHTML = `
                <td>#${venta.idVenta}</td>
                <td>${venta.cliente_nombre}</td>
                <td>Bs. ${parseFloat(venta.total).toFixed(2)}</td>
                
                <td>
                    <span class="badge ${badgePagoColor}">
                        ${venta.estadoPago || 'PENDIENTE'}
                    </span>
                </td>

                <td>
                    <span class="badge ${badgePedidoColor}">
                        ${venta.estadoPedido || 'RECIBIDO'}
                    </span>
                </td>

                <td>${venta.redSocialOrigen}</td>
                
                <td>
                    <button class="btn btn-sm btn-info" onclick="verVenta(${venta.idVenta})" title="Ver detalle">👁️</button>
                    
                    <button class="btn btn-sm btn-warning" onclick="cambiarPago(${venta.idVenta})" title="Cambiar Pago">💰</button>
                    
                    <button class="btn btn-sm btn-success" onclick="cambiarEstado(${venta.idVenta})" title="Cambiar Envío">📦</button>
                </td>
            `;
            tbody.appendChild(fila);
        });
    } catch (error) {
        console.error('Error cargando ventas:', error);
    }
}

// 2. VER DETALLE (El Ojito)
async function verVenta(ventaId) {
    try {
        const data = await getVentas();
        const venta = (data.results || []).find(v => v.idVenta === ventaId);

        if (!venta) return alert("No se encontró la venta");

        // Dentro de verVenta(ventaId), actualiza el detalleHtml:
        let detalleHtml = `
            <p><strong>Cliente:</strong> ${venta.cliente_nombre}</p>
            <p><strong>Estado de Pago:</strong> <span class="badge ${venta.estadoPago === 'PAGADO' ? 'bg-success' : 'bg-danger'}">${venta.estadoPago}</span></p>
            <p><strong>Estado de Envío:</strong> <span class="badge bg-info">${venta.estadoPedido}</span></p>
            <hr>
            <h6>Productos:</h6><ul>`;

        if (venta.detalles && venta.detalles.length > 0) {
            venta.detalles.forEach(d => {
                // 👇 CAMBIO AQUÍ: Accedemos al objeto producto y luego a su nombre
                const nombre = d.producto ? d.producto.nombreProd : 'Producto desconocido';
                detalleHtml += `<li>${d.cantidad}x ${nombre} - Bs. ${parseFloat(d.subtotal).toFixed(2)}</li>`;
            });
        } else {
            detalleHtml += `<li>No hay detalles</li>`;
        }

        detalleHtml += `</ul><h5 class="mt-3">Total: Bs. ${parseFloat(venta.total).toFixed(2)}</h5>`;
        document.getElementById('detalleVentaContent').innerHTML = detalleHtml;
        new bootstrap.Modal(document.getElementById('detalleVentaModal')).show();
    } catch (error) {
        alert('Error al cargar detalle');
    }
}
// ==================== FUNCIONES DE ACTUALIZACIÓN DE ESTADOS ====================

// 1. CAMBIAR ESTADO DE PAGO (Nueva Función)
async function cambiarPago(ventaId) {
    const opcion = prompt('Cambiar estado de pago:\n1: PENDIENTE\n2: PAGADO');
    const estados = { '1': 'PENDIENTE', '2': 'PAGADO' };
    const nuevoEstado = estados[opcion];

    if (nuevoEstado) {
        try {
            // Enviamos un objeto JSON con la llave exacta que espera el modelo
            await updateVentaEstado(ventaId, { estadoPago: nuevoEstado }); 
            alert('¡Pago actualizado!');
            await loadVentas(); // Recarga la tabla
        } catch (error) {
            alert('Error al actualizar pago: ' + error.message);
        }
    }
}

// 2. CAMBIAR ESTADO DE PEDIDO (Corregida para evitar el error)
async function cambiarEstado(ventaId) {
    const opcion = prompt('Nuevo estado del pedido:\n1: RECIBIDO\n2: PREPARACION\n3: ENVIADO\n4: ENTREGADO');
    const estados = { 
        '1': 'RECIBIDO', 
        '2': 'PREPARACION', 
        '3': 'ENVIADO', 
        '4': 'ENTREGADO' 
    };
    const nuevoEstado = estados[opcion];

    if (nuevoEstado) {
        try {
            // IMPORTANTE: Enviamos el objeto con la llave 'estadoPedido'
            // Esto es lo que soluciona el error de tu segunda imagen
            await updateVentaEstado(ventaId, { estadoPedido: nuevoEstado }); 
            alert('¡Estado de envío actualizado!');
            await loadVentas();
        } catch (error) {
            alert('Error al actualizar pedido: ' + error.message);
        }
    }
}
// 4. REGISTRAR NUEVA VENTA
async function handleVentaSubmit(e) {
    e.preventDefault();
    const form = e.target;
    
    // Capturamos los nuevos campos del formulario
    const cliente = form.cliente.value;
    const redSocial = form.redSocialOrigen.value;
    const estadoPago = form.estadoPago.value;     // <--- Nuevo
    const estadoPedido = form.estadoPedido.value; // <--- Nuevo
    
    const detalles = [];
    document.querySelectorAll('.detalle-row').forEach(row => {
        const productoId = row.querySelector('[name="detalle-producto"]').value;
        const cantidad = parseInt(row.querySelector('[name="detalle-cantidad"]').value);
        if (productoId && cantidad > 0) {
            detalles.push({ producto_id: productoId, cantidad: cantidad });
        }
    });

    if (detalles.length === 0) return alert('Agregá al menos un producto');

    try {
        const data = {
            cliente: cliente,
            redSocialOrigen: redSocial,
            estadoPago: estadoPago,     // <--- Enviamos al backend
            estadoPedido: estadoPedido, // <--- Enviamos al backend
            detalles: detalles,
            emprendedor: typeof emprendedorId !== 'undefined' ? emprendedorId : 1 
        };
        
        await createVenta(data);
        alert('Venta registrada exitosamente');
        form.reset();
        bootstrap.Modal.getInstance(document.getElementById('ventaModal')).hide();
        await loadVentas();
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

//------------ FUNCIONES AUXILIARES PARA CALCULAR TOTALES EN EL MODAL DE VENTAS ------------
function calcularTotalVenta() {
    let subtotalGeneral = 0;
    const IVA_BOLIVIA = 0.13;

    // Buscamos todas las filas de detalles
    const filas = document.querySelectorAll('.detalle-row'); 

    filas.forEach(fila => {
        const select = fila.querySelector('select[name="detalle-producto"]');
        const input = fila.querySelector('input[name="detalle-cantidad"]');
        
        // Obtenemos el precio del data-attribute que pusimos en el paso 1
        const precio = parseFloat(select.options[select.selectedIndex].dataset.precio || 0);
        const cantidad = parseFloat(input.value || 0);

        subtotalGeneral += (precio * cantidad);
    });

    const montoIVA = subtotalGeneral * IVA_BOLIVIA;
    const totalConIVA = subtotalGeneral + montoIVA;

    const divTotal = document.getElementById('totalDisplay'); 
    if (divTotal) {
        divTotal.innerHTML = `<strong>Total:</strong> Bs. ${totalConIVA.toFixed(2)} (IVA 13%: Bs. ${montoIVA.toFixed(2)})`;
    }
}

async function addDetalleVenta() {
    const container = document.getElementById('detallesContainer');
    const productosData = await getProductos();
    const productos = productosData.results || productosData;

    // 1. Creamos el elemento div de la fila
    const row = document.createElement('div');
    row.className = 'detalle-row row mb-2';

    // 2. Construimos las opciones incluyendo el PRECIO en un data-attribute
    const prodOptions = productos.map(p => 
        `<option value="${p.idProducto}" data-precio="${p.precioVenta || p.precio}">${p.nombreProd}</option>`
    ).join('');

    row.innerHTML = `
        <div class="col-md-6">
            <select class="form-control" name="detalle-producto" required>
                <option value="" data-precio="0">Selecciona producto</option>
                ${prodOptions}
            </select>
        </div>
        <div class="col-md-4">
            <input type="number" class="form-control" name="detalle-cantidad" min="1" value="1" placeholder="Cantidad">
        </div>
        <div class="col-md-2">
            <button type="button" class="btn btn-danger btn-sm btn-remove">✕</button>
        </div>
    `;

    // 3. ASIGNAR LOS EVENTOS PARA EL CÁLCULO AUTOMÁTICO
    const select = row.querySelector('select');
    const input = row.querySelector('input');
    const btnRemove = row.querySelector('.btn-remove');

    // Cada vez que cambie el producto o la cantidad, calculamos
    select.addEventListener('change', calcularTotalVenta);
    input.addEventListener('input', calcularTotalVenta);
    
    btnRemove.addEventListener('click', () => {
        row.remove();
        calcularTotalVenta(); // Recalcular al eliminar
    });

    container.appendChild(row); // Usamos appendChild para no borrar lo anterior
}

async function cambiarEstado(idVenta) {
    // 1. Definimos las opciones para evitar errores de escritura
    const mensaje = "Seleccione el nuevo estado:\n" +
                    "1. RECIBIDO\n" +
                    "2. EN PREPARACIÓN\n" +
                    "3. ENVIADO\n" +
                    "4. ENTREGADO";

    const seleccion = prompt(mensaje, "3"); // "3" por defecto (Enviado)

    if (!seleccion) return; // Si cancela

    // 2. Mapeamos el número al texto que espera Django
    const mapeoEstados = {
        "1": "RECIBIDO",
        "2": "EN PREPARACIÓN",
        "3": "ENVIADO",
        "4": "ENTREGADO"
    };

    const estadoFinal = mapeoEstados[seleccion];

    if (!estadoFinal) {
        alert("Opción no válida. Por favor, ingrese un número del 1 al 4.");
        return;
    }

    try {
        // 3. Enviamos el cambio
        // Nota: Si Django no cambia nada, revisa si el campo es 'estado_pedido' (con guion bajo)
        await updateVentaEstado(idVenta, { 
            estadoPedido: estadoFinal 
        });

        alert(`📦 Pedido actualizado a: ${estadoFinal}`);
        loadVentas(); // Recarga la tabla
    } catch (error) {
        console.error("Error al actualizar:", error);
        alert("No se pudo actualizar el estado. Revisa la consola (F12).");
    }
}


// ==================== REPORTES ====================

async function generarReporte() {
    const fechaInicio = document.getElementById('reportFechaInicio').value;
    const fechaFin = document.getElementById('reportFechaFin').value;

    if (!fechaInicio || !fechaFin) {
        alert('Selecciona ambas fechas');
        return;
    }

    try {
        const reporte = await getResumenPeriodo(fechaInicio, fechaFin);
        displayReporte(reporte);
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

function displayReporte(reporte) {
    const container = document.getElementById('reporteContainer');
    const html = `
        <div class="card">
            <div class="card-body">
                <h5>Resumen de Período</h5>
                <ul class="list-group">
                    <li class="list-group-item"><strong>Total de Ventas:</strong> ${reporte.total_ventas}</li>
                    <li class="list-group-item"><strong>Subtotal:</strong> Bs. ${parseFloat(reporte.monto_subtotal).toFixed(2)}</li>
                    <li class="list-group-item"><strong>IVA (13%):</strong> Bs. ${parseFloat(reporte.monto_iva).toFixed(2)}</li>
                    <li class="list-group-item"><strong>Total Ingresos:</strong> Bs. ${parseFloat(reporte.monto_total).toFixed(2)}</li>
                    <li class="list-group-item"><strong>Items Vendidos:</strong> ${reporte.total_items}</li>
                </ul>
            </div>
        </div>
    `;
    container.innerHTML = html;
}
