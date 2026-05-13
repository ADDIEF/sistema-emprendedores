from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Emprendedor, Cliente, PalabraClave, Producto, Venta, DetalleVenta


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class EmprendedorSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Emprendedor
        fields = ['idEmprendedor', 'nombreEmp', 'apPaterno', 'apMaterno', 'celular', 
                  'email', 'nombreTienda', 'slugCatalogo', 'user']


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ['idCliente', 'nombre', 'whatsapp', 'departamento', 'ciudad', 'emprendedor']


class PalabraClaveSerializer(serializers.ModelSerializer):
    class Meta:
        model = PalabraClave
        fields = ['idPalabra', 'nombrePalabra']


class ProductoSerializer(serializers.ModelSerializer):
    palabrasClaves = PalabraClaveSerializer(many=True, read_only=True)
    palabrasClaveIds = serializers.PrimaryKeyRelatedField(
        queryset=PalabraClave.objects.all(),
        many=True,
        write_only=True,
        source='palabrasClaves',
        required=False
    )
    
    class Meta:
        model = Producto
        fields = ['idProducto', 'emprendedor', 'nombreProd', 'descripcion', 'categoria',
                  'precio', 'costoAdquisicion', 'stockActual', 'puntoReorden', 'lote',
                  'fechaVencimiento', 'leadTime', 'safetyStock', 'palabrasClaves',
                  'palabrasClaveIds', 'createdAt', 'updatedAt']
                  
        # 2. AGREGA 'emprendedor' A ESTA LISTA 👇
        read_only_fields = ['idProducto', 'emprendedor', 'createdAt', 'updatedAt']

class DetalleVentaSerializer(serializers.ModelSerializer):
    producto = ProductoSerializer(read_only=True)
    productoId = serializers.PrimaryKeyRelatedField(
        queryset=Producto.objects.all(),
        write_only=True,
        source='producto'
    )
    
    class Meta:
        model = DetalleVenta
        fields = ['idDetalleVenta', 'venta', 'producto', 'productoId', 'cantidad',
                  'precioUnitario', 'subtotal']
        read_only_fields = ['idDetalleVenta', 'subtotal']


class VentaSerializer(serializers.ModelSerializer):
    detalles = DetalleVentaSerializer(many=True, read_only=True)
    cliente_nombre = serializers.CharField(source='cliente.nombre', read_only=True)
    
    class Meta:
        model = Venta
        fields = ['idVenta', 'emprendedor', 'cliente', 'cliente_nombre', 'fechaVenta',
                  'subtotal', 'iva', 'total', 'estadoPago', 'estadoPedido',
                  'redSocialOrigen', 'detalles']
        read_only_fields = ['idVenta', 'fechaVenta', 'subtotal', 'iva', 'total']


class VentaDetailSerializer(serializers.ModelSerializer):
    detalles = DetalleVentaSerializer(many=True)
    
    class Meta:
        model = Venta
        fields = ['idVenta', 'emprendedor', 'cliente', 'fechaVenta', 'subtotal',
                  'iva', 'total', 'estadoPago', 'estadoPedido', 'redSocialOrigen', 'detalles']
