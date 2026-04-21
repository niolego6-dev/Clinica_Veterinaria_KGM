from django.db import models

class Dueno(models.Model):
    dueno_id         = models.AutoField(primary_key=True)
    nombre_completo  = models.CharField(max_length=100)
    email            = models.CharField(max_length=100, unique=True)
    telefono         = models.CharField(max_length=20, blank=True, null=True)
    direccion        = models.CharField(max_length=150, blank=True, null=True)
    tipo_documento   = models.CharField(max_length=20, blank=True, null=True)
    numero_documento = models.BinaryField(blank=True, null=True)
    fecha_registro   = models.DateField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'duenos'
        managed  = False  # Django no tocara esta tabla, ya la creamos en SQL

    def __str__(self):
        return self.nombre_completo


class Mascota(models.Model):
    mascota_id         = models.AutoField(primary_key=True)
    nombre             = models.CharField(max_length=50)
    especie            = models.CharField(max_length=50, blank=True, null=True)
    raza               = models.CharField(max_length=50, blank=True, null=True)
    edad               = models.IntegerField(blank=True, null=True)
    peso               = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    dueno              = models.ForeignKey(Dueno, on_delete=models.CASCADE, db_column='dueno_id')
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'mascotas'
        managed  = False

    def __str__(self):
        return self.nombre


class Veterinario(models.Model):
    veterinario_id     = models.AutoField(primary_key=True)
    nombre_completo    = models.CharField(max_length=100)
    especialidad       = models.CharField(max_length=50, blank=True, null=True)
    cedula_profesional = models.BinaryField(blank=True, null=True)
    usuario            = models.CharField(max_length=50, unique=True)
    contrasena         = models.BinaryField(blank=True, null=True)
    estado             = models.CharField(max_length=20, default='Activo')
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'veterinarios'
        managed  = False

    def __str__(self):
        return self.nombre_completo


class Consulta(models.Model):
    ESTADOS = [
        ('Pendiente',  'Pendiente'),
        ('En Proceso', 'En Proceso'),
        ('Atendida',   'Atendida'),
        ('Cancelada',  'Cancelada'),
    ]
    consulta_id        = models.AutoField(primary_key=True)
    mascota            = models.ForeignKey(Mascota, on_delete=models.CASCADE, db_column='mascota_id')
    veterinario        = models.ForeignKey(Veterinario, on_delete=models.CASCADE, db_column='veterinario_id')
    fecha_consulta     = models.DateTimeField(auto_now_add=True)
    motivo             = models.CharField(max_length=250, blank=True, null=True)
    estado             = models.CharField(max_length=20, choices=ESTADOS, default='Pendiente')
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'consultas'
        managed  = False

    def __str__(self):
        return f'Consulta {self.consulta_id} - {self.mascota}'


class Tratamiento(models.Model):
    tratamiento_id     = models.AutoField(primary_key=True)
    consulta           = models.ForeignKey(Consulta, on_delete=models.CASCADE, db_column='consulta_id')
    diagnostico        = models.BinaryField(blank=True, null=True)
    tratamiento        = models.BinaryField(blank=True, null=True)
    observaciones      = models.BinaryField(blank=True, null=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'tratamientos'
        managed  = False


class Factura(models.Model):
    factura_id         = models.AutoField(primary_key=True)
    consulta           = models.ForeignKey(Consulta, on_delete=models.CASCADE, db_column='consulta_id')
    fecha              = models.DateField(auto_now_add=True)
    total              = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago        = models.CharField(max_length=30, blank=True, null=True)
    referencia_pago    = models.BinaryField(blank=True, null=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'facturas'
        managed  = False


class DetalleFactura(models.Model):
    detalle_id         = models.AutoField(primary_key=True)
    factura            = models.ForeignKey(Factura, on_delete=models.CASCADE, db_column='factura_id')
    concepto           = models.CharField(max_length=100, blank=True, null=True)
    cantidad           = models.IntegerField(blank=True, null=True)
    precio_unitario    = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    subtotal           = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'detalle_facturas'
        managed  = False