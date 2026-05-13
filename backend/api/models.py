from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


class Emprendedor(models.Model):
    idEmprendedor = models.AutoField(primary_key=True)
    nombreEmp = models.CharField(max_length=100)
    apPaterno = models.CharField(max_length=100)
    apMaterno = models.CharField(max_length=100, null=True, blank=True)
    celular = models.CharField(max_length=20)
    email = models.EmailField(unique=True)
    contrasena = models.CharField(max_length=255)
    nombreTienda = models.CharField(max_length=150)
    slugCatalogo = models.CharField(max_length=150, unique=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    
    class Meta:
        db_table = 'emprendedor'
    
    def __str__(self):
        return f"{self.nombreTienda} - {self.email}"


class Cliente(models.Model):
    idCliente = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=150)
    whatsapp = models.CharField(max_length=20, unique=True)
    departamento = models.CharField(max_length=100)
    ciudad = models.CharField(max_length=100)
    emprendedor = models.ForeignKey(Emprendedor, on_delete=models.CASCADE, related_name='clientes')
    
    class Meta:
        db_table = 'cliente'
    
    def __str__(self):
        return f"{self.nombre} - {self.whatsapp}"


class PalabraClave(models.Model):
    idPalabra = models.AutoField(primary_key=True)
    nombrePalabra = models.CharField(max_length=100, unique=True)
    
    class Meta:
        db_table = 'palabra_clave'
    
    def __str__(self):
        return self.nombrePalabra


class Producto(models.Model):
    idProducto = models.AutoField(primary_key=True)
    emprendedor = models.ForeignKey(Emprendedor, on_delete=models.CASCADE, related_name='productos')
    nombreProd = models.CharField(max_length=150)
    descripcion = models.TextField(null=True, blank=True)
    categoria = models.CharField(max_length=100)
    precio = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
    costoAdquisicion = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
    stockActual = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    puntoReorden = models.IntegerField(default=5, validators=[MinValueValidator(0)])
    lote = models.CharField(max_length=50, null=True, blank=True)
    fechaVencimiento = models.DateField(null=True, blank=True)
    leadTime = models.IntegerField(default=7, help_text="Días de entrega del proveedor")
    safetyStock = models.IntegerField(default=0, help_text="Stock de seguridad")
    palabrasClaves = models.ManyToManyField(PalabraClave, related_name='productos', blank=True)
    createdAt = models.DateTimeField(auto_now_add=True)
    updatedAt = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'producto'
        indexes = [
            models.Index(fields=['categoria']),
            models.Index(fields=['emprendedor']),
        ]
    
    def __str__(self):
        return f"{self.nombreProd} - {self.categoria}"




class Venta(models.Model):
    # Usamos claves simples (sin acentos) para evitar errores en el Frontend/API
    ESTADO_PAGO_CHOICES = [
        ('PAGADO', 'Pagado'),
        ('PENDIENTE', 'Pendiente'),
    ]
    
    ESTADO_PEDIDO_CHOICES = [
        ('RECIBIDO', 'Recibido'),
        ('PREPARACION', 'En preparación'),
        ('ENVIADO', 'Enviado'),
        ('ENTREGADO', 'Entregado'),
    ]
    
    RED_SOCIAL_CHOICES = [
        ('WHATSAPP', 'WhatsApp'),
        ('FACEBOOK', 'Facebook'),
        ('INSTAGRAM', 'Instagram'),
        ('TIKTOK', 'TikTok'),
    ]
    
    idVenta = models.AutoField(primary_key=True)
    emprendedor = models.ForeignKey('Emprendedor', on_delete=models.CASCADE, related_name='ventas')
    cliente = models.ForeignKey('Cliente', on_delete=models.CASCADE, related_name='compras')
    fechaVenta = models.DateTimeField(auto_now_add=True)
    
    # Estos campos se calcularán automáticamente
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    iva = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    estadoPago = models.CharField(max_length=20, choices=ESTADO_PAGO_CHOICES, default='PENDIENTE')
    estadoPedido = models.CharField(max_length=20, choices=ESTADO_PEDIDO_CHOICES, default='RECIBIDO')
    redSocialOrigen = models.CharField(max_length=20, choices=RED_SOCIAL_CHOICES)

    class Meta:
        db_table = 'venta'

    def calcular_totales(self):
        """Calcula el total basado en los detalles y el IVA (13% Ley 843)"""
        # Sumamos el subtotal de cada detalle
        detalles = self.detalles.all()
        self.subtotal = sum(detalle.subtotal for detalle in detalles)
        # En Bolivia, el IVA (13%) suele estar incluido o se calcula aparte
        # Si el precio ya incluye IVA, el desglose es:
        self.iva = self.subtotal * Decimal('0.13')
        self.total = self.subtotal
        self.save()

    def __str__(self):
        return f"Pedido {self.idVenta} - {self.estadoPedido}"

class DetalleVenta(models.Model):
    idDetalleVenta = models.AutoField(primary_key=True)
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey('Producto', on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    precioUnitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        # El subtotal del detalle siempre es cantidad * precio
        self.subtotal = self.cantidad * self.precioUnitario
        super().save(*args, **kwargs)
        # Cada vez que guardamos un detalle, pedimos a la venta que se actualice
        self.venta.calcular_totales()

    class Meta:
        db_table = 'detalle_venta'