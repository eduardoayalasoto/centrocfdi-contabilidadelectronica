from django.db import models
from django.contrib.auth.models import User
import uuid


class Company(models.Model):
    """Modelo para empresas que procesan contabilidad electrónica"""
    name = models.CharField(max_length=200, verbose_name="Nombre de la empresa")
    rfc = models.CharField(max_length=13, unique=True, verbose_name="RFC")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Empresa"
        verbose_name_plural = "Empresas"
    
    def __str__(self):
        return f"{self.name} ({self.rfc})"


class AccountingFile(models.Model):
    """Modelo para archivos de contabilidad electrónica"""
    
    FILE_TYPES = [
        ('XML', 'XML - Catálogo de Cuentas'),
        ('BALANZA', 'XML - Balanza de Comprobación'),
        ('POLIZA', 'XML - Pólizas del Período'),
        ('AUXILIAR', 'XML - Auxiliar de Cuenta'),
        ('EXCEL', 'Excel - Datos de entrada'),
        ('CSV', 'CSV - Datos de entrada'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING', 'Pendiente'),
        ('PROCESSING', 'Procesando'),
        ('COMPLETED', 'Completado'),
        ('ERROR', 'Error'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, verbose_name="Empresa")
    file_type = models.CharField(max_length=20, choices=FILE_TYPES, verbose_name="Tipo de archivo")
    original_file = models.FileField(upload_to='uploads/original/', verbose_name="Archivo original")
    transformed_file = models.FileField(upload_to='uploads/transformed/', blank=True, null=True, verbose_name="Archivo transformado")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', verbose_name="Estado")
    upload_date = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de subida")
    processed_date = models.DateTimeField(null=True, blank=True, verbose_name="Fecha de procesamiento")
    error_message = models.TextField(blank=True, null=True, verbose_name="Mensaje de error")
    
    # Metadatos para archivos de contabilidad electrónica mexicana
    period_year = models.IntegerField(verbose_name="Año del período", help_text="Año del período contable")
    period_month = models.IntegerField(verbose_name="Mes del período", help_text="Mes del período contable (1-12)")
    
    class Meta:
        verbose_name = "Archivo de Contabilidad"
        verbose_name_plural = "Archivos de Contabilidad"
        ordering = ['-upload_date']
    
    def __str__(self):
        return f"{self.company.name} - {self.get_file_type_display()} - {self.period_year}/{self.period_month:02d}"


class TransformationLog(models.Model):
    """Log de transformaciones realizadas"""
    accounting_file = models.ForeignKey(AccountingFile, on_delete=models.CASCADE, related_name='logs')
    step = models.CharField(max_length=100, verbose_name="Paso de transformación")
    message = models.TextField(verbose_name="Mensaje")
    timestamp = models.DateTimeField(auto_now_add=True)
    is_error = models.BooleanField(default=False, verbose_name="Es error")
    
    class Meta:
        verbose_name = "Log de Transformación"
        verbose_name_plural = "Logs de Transformación"
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.accounting_file} - {self.step}"
