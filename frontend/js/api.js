// API Base URL
const API_BASE = 'http://localhost:8000/api';

// Token almacenado en localStorage
let authToken = localStorage.getItem('authToken');
let emprendedorId = localStorage.getItem('emprendedorId');

// ==================== AXIOS/FETCH HELPER ====================

async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json',
        }
    };

    if (authToken) {
        options.headers['Authorization'] = `Token ${authToken}`;
    }

    if (data) {
        options.body = JSON.stringify(data);
    }

    try {
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        if (!response.ok) {
            if (response.status === 401) {
                logout();
                throw new Error('Sesión expirada');
            }
            throw new Error(`Error: ${response.statusText}`);
        }
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// ==================== AUTH ====================

async function register(data) {
    return apiCall('/auth/register/', 'POST', data);
}

async function login(email, password) {
    const response = await apiCall('/auth/login/', 'POST', { email, password });
    if (response.token) {
        authToken = response.token;
        emprendedorId = response.emprendedor.idEmprendedor;
        localStorage.setItem('authToken', authToken);
        localStorage.setItem('emprendedorId', emprendedorId);
        localStorage.setItem('emprendedor', JSON.stringify(response.emprendedor));
    }
    return response;
}

function logout() {
    localStorage.clear();
    window.location.href = 'login.html';
}

// ==================== PRODUCTOS ====================

async function getProductos() {
    return apiCall('/productos/');
}

async function createProducto(data) {
    return apiCall('/productos/', 'POST', data);
}

async function updateProducto(id, data) {
    return apiCall(`/productos/${id}/`, 'PATCH', data);
}

async function deleteProducto(id) {
    return apiCall(`/productos/${id}/`, 'DELETE');
}

async function getProductoROPInfo(id) {
    return apiCall(`/productos/${id}/rop_info/`);
}

async function getAlertasROP() {
    return apiCall('/productos/alertas/');
}

async function getProductosBajaRotacion() {
    return apiCall('/productos/baja_rotacion/');
}

// ==================== CLIENTES ====================

async function getClientes() {
    return apiCall('/clientes/');
}

async function createCliente(data) {
    return apiCall('/clientes/', 'POST', data);
}

async function updateCliente(id, data) {
    return apiCall(`/clientes/${id}/`, 'PATCH', data);
}

async function deleteCliente(id) {
    return apiCall(`/clientes/${id}/`, 'DELETE');
}

// ==================== VENTAS CORREGIDO ====================

async function getVentas() {
    return apiCall('/ventas/');
}

async function createVenta(data) {
    return apiCall('/ventas/', 'POST', data);
}

// ESTA ES LA QUE DEBES REEMPLAZAR:
async function updateVentaEstado(id, data) {
    // Usamos apiCall para que use 'API_BASE' y el token 'authToken' automáticamente
    // El endpoint debe terminar en / (slash) para que Django no de error
    return apiCall(`/ventas/${id}/`, 'PATCH', data);
}

// ==================== PALABRAS CLAVE ====================

async function getPalabrasClave() {
    return apiCall('/palabras-claves/');
}

// Agrega esto al final de js/api.js si no está
async function getResumenPeriodo(fechaInicio, fechaFin) {
    // Usamos apiCall que ya tiene configurado el API_BASE y el Token
    return apiCall(`/ventas/resumen_periodo/?fecha_inicio=${fechaInicio}&fecha_fin=${fechaFin}`);
}
