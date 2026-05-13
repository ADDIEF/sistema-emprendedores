from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
from .models import Emprendedor, Cliente, PalabraClave, Producto, Venta, DetalleVenta
from .serializers import (
    EmprendedorSerializer, ClienteSerializer, PalabraClaveSerializer,
    ProductoSerializer, VentaSerializer, VentaDetailSerializer, DetalleVentaSerializer
)
from .services import InventoryService, ReporteService


# ==================== AUTH VIEWS ====================

from django.db import transaction # ¡Añade esto arriba con los otros imports!

class RegisterView(generics.CreateAPIView):
    """Endpoint para registro de emprendedores"""
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        data = request.data
        
        # Validaciones
        if not data.get('email') or not data.get('password'):
            return Response({'error': 'Email y contraseña son obligatorios'}, status=status.HTTP_400_BAD_REQUEST)
        
        if User.objects.filter(username=data.get('email')).exists():
            return Response({'error': 'El email ya está registrado'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Envolvemos en una transacción: Si falla abajo, no guarda nada a medias
            with transaction.atomic():
                # 1. Crear usuario Django
                user = User.objects.create_user(
                    username=data.get('email'),
                    email=data.get('email'),
                    password=data.get('password'),
                    first_name=data.get('nombreEmp', ''),
                    last_name=data.get('apPaterno', '')
                )
                
                # 2. Crear Emprendedor
                emprendedor = Emprendedor.objects.create(
                    user=user,
                    email=data.get('email'),
                    nombreEmp=data.get('nombreEmp', ''),
                    apPaterno=data.get('apPaterno', ''),
                    apMaterno=data.get('apMaterno', ''),
                    celular=data.get('celular', ''),
                    contrasena=make_password(data.get('password', '')),
                    nombreTienda=data.get('nombreTienda', ''),
                    slugCatalogo=data.get('slugCatalogo', '')
                )
                
                # 3. Crear token
                token, _ = Token.objects.get_or_create(user=user)
                
                return Response({
                    'message': 'Emprendedor registrado exitosamente',
                    'token': token.key,
                    'emprendedor': EmprendedorSerializer(emprendedor).data
                }, status=status.HTTP_201_CREATED)

        except Exception as e:
            # ¡AQUÍ ATRAPAMOS EL ERROR Y LO IMPRIMIMOS!
            print("🔥 ERROR AL CREAR EMPRENDEDOR:", str(e))
            return Response(
                {'error': f'Error interno: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class LoginView(generics.GenericAPIView):
    """Endpoint para login de emprendedores"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        try:
            user = User.objects.get(username=email)
            if not user.check_password(password):
                return Response(
                    {'error': 'Credenciales inválidas'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            token, _ = Token.objects.get_or_create(user=user)
            emprendedor = Emprendedor.objects.get(user=user)
            
            return Response({
                'message': 'Login exitoso',
                'token': token.key,
                'emprendedor': EmprendedorSerializer(emprendedor).data
            }, status=status.HTTP_200_OK)
        
        except User.DoesNotExist:
            return Response(
                {'error': 'Usuario no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )


# ==================== PRODUCTO VIEWS ====================

class ProductoViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de productos.
    Incluye cálculo automático de ROP, alertas y validaciones de dominio.
    """
    serializer_class = ProductoSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Retorna solo productos del emprendedor autenticado"""
        user = self.request.user
        emprendedor = Emprendedor.objects.filter(user=user).first()
        if emprendedor:
            return Producto.objects.filter(emprendedor=emprendedor)
        return Producto.objects.none()
    
    def perform_create(self, serializer):
        """Crea producto y calcula ROP automáticamente"""
        user = self.request.user
        emprendedor = Emprendedor.objects.get(user=user)
        
        # Validaciones de dominio
        precio = serializer.validated_data.get('precio')
        costo = serializer.validated_data.get('costoAdquisicion')
        categoria = serializer.validated_data.get('categoria')
        lote = serializer.validated_data.get('lote')
        fecha_vencimiento = serializer.validated_data.get('fechaVencimiento')
        
        # Margen de sostenibilidad
        InventoryService.validar_margen_sostenibilidad(precio, costo)
        
        # Control sanitario
        InventoryService.validar_requerimientos_sanitarios(categoria, lote, fecha_vencimiento)
        
        # Guardar producto
        producto = serializer.save(emprendedor=emprendedor)
        
        # Calcular ROP automáticamente
        InventoryService.actualizar_rop_producto(producto)
    
    def perform_update(self, serializer):
        """Actualiza producto y recalcula ROP si es necesario"""
        precio = serializer.validated_data.get('precio')
        costo = serializer.validated_data.get('costoAdquisicion')
        
        if precio and costo:
            InventoryService.validar_margen_sostenibilidad(precio, costo)
        
        producto = serializer.save()
        InventoryService.actualizar_rop_producto(producto)
    
    @action(detail=True, methods=['get'])
    def rop_info(self, request, pk=None):
        """Obtiene información detallada del ROP de un producto"""
        producto = self.get_object()
        rop_data = InventoryService.calcular_rop(producto)
        rop_data['stock_actual'] = producto.stockActual
        rop_data['alerta_stock_bajo'] = InventoryService.verificar_alerta_rop(producto)
        
        return Response(rop_data, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def alertas(self, request):
        """Retorna productos con stock bajo (alertas ROP)"""
        productos = self.get_queryset().filter(
            stockActual__lte=100
        ).order_by('stockActual')
        
        alertas = []
        for producto in productos:
            if InventoryService.verificar_alerta_rop(producto):
                alertas.append({
                    'producto': ProductoSerializer(producto).data,
                    'alerta_tipo': 'stock_bajo',
                    'rop': producto.puntoReorden
                })
        
        return Response(alertas, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def baja_rotacion(self, request):
        """Retorna productos de baja rotación para ofertas"""
        user = request.user
        emprendedor = Emprendedor.objects.get(user=user)
        
        productos = InventoryService.obtener_productos_baja_rotacion(emprendedor)
        serializer = self.get_serializer(productos, many=True)
        
        return Response({
            'total': productos.count(),
            'productos': serializer.data,
            'recomendacion': 'Estos productos tienen baja rotación. Considera ofertas del día.'
        }, status=status.HTTP_200_OK)


# ==================== CLIENTE VIEWS ====================

class ClienteViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de clientes"""
    serializer_class = ClienteSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Retorna solo clientes del emprendedor autenticado"""
        user = self.request.user
        emprendedor = Emprendedor.objects.filter(user=user).first()
        if emprendedor:
            return Cliente.objects.filter(emprendedor=emprendedor)
        return Cliente.objects.none()
    
    def perform_create(self, serializer):
        """Crea cliente asociado al emprendedor"""
        user = self.request.user
        emprendedor = Emprendedor.objects.get(user=user)
        serializer.save(emprendedor=emprendedor)


# ==================== PALABRA CLAVE VIEWS ====================

class PalabraClaveViewSet(viewsets.ModelViewSet):
    """ViewSet para palabras clave de productos"""
    queryset = PalabraClave.objects.all()
    serializer_class = PalabraClaveSerializer


# ==================== VENTA VIEWS ====================

class VentaViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión de ventas.
    Incluye descuento automático de inventario y cálculo de IVA.
    """
    serializer_class = VentaSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Retorna solo ventas del emprendedor autenticado"""
        user = self.request.user
        emprendedor = Emprendedor.objects.filter(user=user).first()
        if emprendedor:
            return Venta.objects.filter(emprendedor=emprendedor).order_by('-fechaVenta')
        return Venta.objects.none()
    
    def create(self, request, *args, **kwargs):
        """Crea una venta con todos sus detalles y actualiza inventario"""
        user = request.user
        emprendedor = Emprendedor.objects.get(user=user)
        
        data = request.data
        cliente_id = data.get('cliente')
        detalles = data.get('detalles', [])
        estado_pago = data.get('estadoPago', 'Pendiente')
        red_social = data.get('redSocialOrigen', 'WhatsApp')
        
        # Validaciones
        if not cliente_id or not detalles:
            return Response(
                {'error': 'Cliente y detalles de venta son obligatorios'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            cliente = Cliente.objects.get(idCliente=cliente_id, emprendedor=emprendedor)
        except Cliente.DoesNotExist:
            return Response(
                {'error': 'Cliente no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Calcular totales y validar stock
        subtotal = Decimal('0.00')
        
        for detalle in detalles:
            try:
                producto = Producto.objects.get(
                    idProducto=detalle['producto_id'],
                    emprendedor=emprendedor
                )
            except Producto.DoesNotExist:
                return Response(
                    {'error': f'Producto {detalle["producto_id"]} no encontrado'},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            cantidad = int(detalle['cantidad'])
            
            # Validar stock disponible
            InventoryService.validar_disponibilidad_stock(producto, cantidad)
            
            # Validar margen sostenibilidad
            InventoryService.validar_margen_sostenibilidad(producto.precio, producto.costoAdquisicion)
            
            subtotal += Decimal(str(producto.precio)) * Decimal(cantidad)
        
        # Calcular IVA y total
        iva = InventoryService.calcular_iva(subtotal)
        total = InventoryService.calcular_total_venta(subtotal)
        
        # Crear venta
        venta = Venta.objects.create(
            emprendedor=emprendedor,
            cliente=cliente,
            subtotal=subtotal,
            iva=iva,
            total=total,
            estadoPago=estado_pago,
            estadoPedido='Recibido',
            redSocialOrigen=red_social
        )
        
        # Crear detalles de venta y actualizar stock
        for detalle in detalles:
            producto = Producto.objects.get(idProducto=detalle['producto_id'])
            cantidad = int(detalle['cantidad'])
            precio_unitario = Decimal(str(detalle.get('precioUnitario', producto.precio)))
            subtotal_item = precio_unitario * Decimal(cantidad)
            
            DetalleVenta.objects.create(
                venta=venta,
                producto=producto,
                cantidad=cantidad,
                precioUnitario=precio_unitario,
                subtotal=subtotal_item
            )
            
            # Actualizar stock
            InventoryService.actualizar_stock_venta(producto, cantidad)
            
            # Recalcular ROP
            InventoryService.actualizar_rop_producto(producto)
        
        serializer = self.get_serializer(venta)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['patch'])
    def actualizar_estado(self, request, pk=None):
        """Actualiza el estado del pedido"""
        venta = self.get_object()
        nuevo_estado = request.data.get('estadoPedido')
        
        estados_validos = ['Recibido', 'En preparación', 'Enviado', 'Entregado']
        if nuevo_estado not in estados_validos:
            return Response(
                {'error': f'Estado inválido. Válidos: {estados_validos}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        venta.estadoPedido = nuevo_estado
        venta.save()
        
        return Response({
            'message': f'Estado actualizado a {nuevo_estado}',
            'venta': VentaSerializer(venta).data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def resumen_periodo(self, request):
        """Obtiene resumen de ventas en un período"""
        fecha_inicio = request.query_params.get('fecha_inicio')
        fecha_fin = request.query_params.get('fecha_fin')
        
        if not fecha_inicio or not fecha_fin:
            return Response(
                {'error': 'Se requieren fecha_inicio y fecha_fin'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            fecha_inicio = datetime.strptime(fecha_inicio, '%Y-%m-%d').date()
            fecha_fin = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Formato de fecha inválido. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = request.user
        emprendedor = Emprendedor.objects.get(user=user)
        
        totales = ReporteService.calcular_totales_reporte(emprendedor, fecha_inicio, fecha_fin)
        
        return Response(totales, status=status.HTTP_200_OK)
