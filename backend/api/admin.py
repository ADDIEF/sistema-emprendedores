from django.contrib import admin
from .models import Emprendedor, Cliente, PalabraClave, Producto, Venta, DetalleVenta


@admin.register(Emprendedor)
class EmprendedorAdmin(admin.ModelAdmin):
    list_display = ['nombreTienda', 'email', 'nombreEmp', 'celular']
    search_fields = ['email', 'nombreTienda']
    list_filter = ['createdAt'] if hasattr(Emprendedor, 'createdAt') else []


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'whatsapp', 'ciudad', 'departamento']
    search_fields = ['nombre', 'whatsapp']
    list_filter = ['ciudad', 'departamento']


@admin.register(PalabraClave)
class PalabraClaveAdmin(admin.ModelAdmin):
    list_display = ['nombrePalabra']
    search_fields = ['nombrePalabra']


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['nombreProd', 'categoria', 'precio', 'stockActual', 'puntoReorden']
    search_fields = ['nombreProd', 'categoria']
    list_filter = ['categoria', 'emprendedor']
    filter_horizontal = ['palabrasClaves']


class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 1


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ['idVenta', 'cliente', 'total', 'estadoPago', 'estadoPedido', 'redSocialOrigen', 'fechaVenta']
    search_fields = ['cliente__nombre']
    list_filter = ['estadoPago', 'estadoPedido', 'redSocialOrigen', 'fechaVenta']
    inlines = [DetalleVentaInline]
    readonly_fields = ['fechaVenta']


@admin.register(DetalleVenta)
class DetalleVentaAdmin(admin.ModelAdmin):
    list_display = ['idDetalleVenta', 'venta', 'producto', 'cantidad', 'subtotal']
    search_fields = ['venta__idVenta', 'producto__nombreProd']
    list_filter = ['venta__fechaVenta']
