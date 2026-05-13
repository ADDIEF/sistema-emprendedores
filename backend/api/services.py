from decimal import Decimal
from datetime import datetime, timedelta
from django.db.models import Sum, Count
from django.utils import timezone
from .models import Producto, DetalleVenta, Venta
from django.conf import settings


class InventoryService:
    """Servicio para cálculos de inventario, ROP y validaciones de dominio"""
    
    IVA_RATE = Decimal(settings.IVA_RATE)
    
    @staticmethod
    def calcular_demanda_diaria(producto):
        """
        Calcula la demanda diaria promedio analizando el histórico de DetalleVenta.
        D = Total unidades vendidas / Días del período
        """
        dias = 30
        fecha_inicio = timezone.now() - timedelta(days=dias)
        
        total_vendidas = DetalleVenta.objects.filter(
            producto=producto,
            venta__fechaVenta__gte=fecha_inicio
        ).aggregate(total=Sum('cantidad'))['total'] or 0
        
        demanda_diaria = Decimal(total_vendidas) / Decimal(dias)
        return max(demanda_diaria, Decimal('1.0'))
    
    @staticmethod
    def calcular_rop(producto, lead_time=None, safety_stock=None):
        """
        Calcula el Punto de Reorden (ROP) con la fórmula:
        ROP = (D * TE) + SS
        
        D: Demanda diaria promedio
        TE: Tiempo de entrega (Lead Time) en días
        SS: Stock de seguridad (Safety Stock)
        """
        # Obtener valores del producto o usar defaults
        lead_time = lead_time or producto.leadTime or settings.LEAD_TIME_DEFAULT
        
        # Calcular demanda diaria
        demanda_diaria = InventoryService.calcular_demanda_diaria(producto)
        
        # Calcular SS si no se proporciona: SS = D * SAFETY_STOCK_PERCENTAGE
        if safety_stock is None:
            safety_stock_percent = Decimal(settings.SAFETY_STOCK_PERCENTAGE)
            safety_stock = int(demanda_diaria * safety_stock_percent)
        
        # Fórmula ROP
        rop = int((demanda_diaria * Decimal(lead_time)) + Decimal(safety_stock))
        
        return {
            'demanda_diaria': float(demanda_diaria),
            'lead_time': lead_time,
            'safety_stock': safety_stock,
            'rop': rop,
            'alerta': rop > 0
        }
    
    @staticmethod
    def actualizar_rop_producto(producto):
        """Actualiza el puntoReorden del producto con el cálculo automático"""
        rop_data = InventoryService.calcular_rop(producto)
        producto.puntoReorden = rop_data['rop']
        producto.safetyStock = rop_data['safety_stock']
        producto.save()
        return rop_data
    
    @staticmethod
    def validar_margen_sostenibilidad(precio_venta, costo_adquisicion):
        """
        Valida que el precio de venta sea >= costo de adquisición.
        Dominio: Margen de Sostenibilidad
        """
        if Decimal(str(precio_venta)) < Decimal(str(costo_adquisicion)):
            raise ValueError("El precio de venta no puede ser menor al costo de adquisición")
        return True
    
    @staticmethod
    def calcular_iva(subtotal):
        """Calcula IVA al 13% (Ley N° 843 Bolivia)"""
        return Decimal(str(subtotal)) * InventoryService.IVA_RATE
    
    @staticmethod
    def calcular_total_venta(subtotal):
        """Calcula total con IVA"""
        iva = InventoryService.calcular_iva(subtotal)
        return Decimal(str(subtotal)) + iva
    
    @staticmethod
    def validar_precision_monetaria(valor):
        """Valida que tenga máximo 2 decimales"""
        decimal_value = Decimal(str(valor))
        if decimal_value.as_tuple().exponent < -2:
            raise ValueError("Máximo 2 decimales permitidos en campos monetarios")
        return True
    
    @staticmethod
    def validar_requerimientos_sanitarios(categoria, lote, fecha_vencimiento):
        """
        Valida requerimientos sanitarios para alimentos y cosméticos.
        Dominio: Control Sanitario (SENASAG)
        """
        categorias_sanitarias = ['alimentos', 'cosméticos', 'alimento', 'cosmético']
        
        if categoria.lower() in categorias_sanitarias:
            if not lote or not fecha_vencimiento:
                raise ValueError(f"Productos de {categoria} requieren Lote y Fecha de Vencimiento")
            
            # Validar que no esté vencido
            if fecha_vencimiento < timezone.now().date():
                raise ValueError("La fecha de vencimiento ya ha pasado")
        
        return True
    
    @staticmethod
    def calcular_plazo_devolucion(fecha_venta):
        """
        Calcula el plazo de devolución (7 días calendario).
        Dominio: Plazos de Devolución - Ley de Protección al Consumidor
        """
        plazo_dias = 7
        fecha_limite = fecha_venta + timedelta(days=plazo_dias)
        return fecha_limite
    
    @staticmethod
    def validar_disponibilidad_stock(producto, cantidad):
        """Valida que hay stock disponible"""
        if producto.stockActual < cantidad:
            raise ValueError(f"Stock insuficiente. Disponible: {producto.stockActual}, Solicitado: {cantidad}")
        return True
    
    @staticmethod
    def actualizar_stock_venta(producto, cantidad):
        """Actualiza stock tras una venta (descontar)"""
        producto.stockActual -= cantidad
        if producto.stockActual < 0:
            producto.stockActual = 0
        producto.save()
        return producto.stockActual
    
    @staticmethod
    def verificar_alerta_rop(producto):
        """
        Verifica si el stock actual está por debajo del ROP.
        Retorna True si hay alerta (stock bajo)
        """
        return producto.stockActual <= producto.puntoReorden
    
    @staticmethod
    def obtener_productos_baja_rotacion(emprendedor, dias=30):
        """
        Identifica productos de baja rotación (Zero-Waste).
        Retorna productos sin ventas en X días.
        """
        fecha_limite = timezone.now() - timedelta(days=dias)
        
        productos_vendidos = DetalleVenta.objects.filter(
            venta__fechaVenta__gte=fecha_limite,
            producto__emprendedor=emprendedor
        ).values_list('producto_id', flat=True).distinct()
        
        productos_baja_rotacion = Producto.objects.filter(
            emprendedor=emprendedor
        ).exclude(idProducto__in=productos_vendidos)
        
        return productos_baja_rotacion
    
    @staticmethod
    def calcular_descuento_oferta(precio_original, porcentaje_descuento):
        """
        Calcula el precio con descuento (para ofertas del día).
        Retorna precio descuentado con 2 decimales.
        """
        descuento = Decimal(str(precio_original)) * (Decimal(str(porcentaje_descuento)) / Decimal('100'))
        precio_final = Decimal(str(precio_original)) - descuento
        return round(precio_final, 2)


class ReporteService:
    """Servicio para generación de reportes"""
    
    @staticmethod
    def obtener_ventas_por_periodo(emprendedor, fecha_inicio, fecha_fin):
        """Obtiene ventas en un período específico"""
        return Venta.objects.filter(
            emprendedor=emprendedor,
            fechaVenta__date__range=[fecha_inicio, fecha_fin]
        ).order_by('-fechaVenta')
    
    @staticmethod
    def obtener_productos_mas_vendidos(emprendedor, limite=10):
        """Obtiene productos más vendidos"""
        productos = DetalleVenta.objects.filter(
            venta__emprendedor=emprendedor
        ).values('producto__idProducto', 'producto__nombreProd').annotate(
            total_cantidad=Sum('cantidad'),
            total_ingresos=Sum('subtotal')
        ).order_by('-total_cantidad')[:limite]
        
        return productos
    
    @staticmethod
    def obtener_clientes_frecuentes(emprendedor, limite=10):
        """Obtiene clientes con más compras"""
        clientes = Venta.objects.filter(
            emprendedor=emprendedor
        ).values('cliente__idCliente', 'cliente__nombre', 'cliente__whatsapp').annotate(
            total_compras=Count('idVenta'),
            monto_total=Sum('total')
        ).order_by('-total_compras')[:limite]
        
        return clientes
    
    @staticmethod
    def obtener_ventas_por_red_social(emprendedor, fecha_inicio=None, fecha_fin=None):
        """Obtiene análisis de ventas por red social de origen"""
        query = Venta.objects.filter(emprendedor=emprendedor)
        
        if fecha_inicio and fecha_fin:
            query = query.filter(fechaVenta__date__range=[fecha_inicio, fecha_fin])
        
        resumen = query.values('redSocialOrigen').annotate(
            total_ventas=Count('idVenta'),
            total_ingresos=Sum('total'),
            total_productos=Sum(
                Sum('detalles__cantidad')
            )
        ).order_by('-total_ingresos')
        
        return resumen
    
    @staticmethod
    def calcular_totales_reporte(emprendedor, fecha_inicio, fecha_fin):
        """Calcula totales para reporte"""
        ventas = Venta.objects.filter(
            emprendedor=emprendedor,
            fechaVenta__date__range=[fecha_inicio, fecha_fin]
        )
        
        totales = {
            'total_ventas': ventas.count(),
            'monto_subtotal': ventas.aggregate(Sum('subtotal'))['subtotal__sum'] or Decimal('0.00'),
            'monto_iva': ventas.aggregate(Sum('iva'))['iva__sum'] or Decimal('0.00'),
            'monto_total': ventas.aggregate(Sum('total'))['total__sum'] or Decimal('0.00'),
            'total_items': DetalleVenta.objects.filter(
                venta__emprendedor=emprendedor,
                venta__fechaVenta__date__range=[fecha_inicio, fecha_fin]
            ).aggregate(Sum('cantidad'))['cantidad__sum'] or 0
        }
        
        return totales
