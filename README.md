# Sistema de Contabilidad Electrónica Mexicana

Un sistema Django para transformar archivos de contabilidad al formato requerido por el SAT de México. Convierte archivos Excel, CSV o XML en formatos de contabilidad electrónica compatibles con los estándares mexicanos.

![Sistema de Contabilidad Electrónica](https://github.com/user-attachments/assets/a9ae30a3-1c5b-4650-b668-f8167baebaff)

## 🚀 Características

- **Múltiples formatos de entrada**: Soporta Excel (.xlsx, .xls), CSV y XML
- **Transformación automática**: Convierte datos a XML de contabilidad electrónica del SAT
- **Gestión de empresas**: Administra múltiples empresas con sus respectivos RFC
- **Seguimiento de procesos**: Log detallado de todas las transformaciones
- **Interfaz moderna**: Interface web responsive con Bootstrap
- **Validación estricta**: Validación de RFC, formatos de archivo y datos contables

## 📋 Formatos Soportados

### Archivos de Entrada
- **Excel (.xlsx, .xls)**: Con columnas específicas para datos contables
- **CSV**: Con las mismas columnas que Excel
- **XML**: Archivos de contabilidad electrónica existentes para validación

### Archivos de Salida
- **Balanza de Comprobación (XML)**: Formato SAT versión 1.3
- **Catálogo de Cuentas (XML)**: Formato SAT (futuro)
- **Pólizas del Período (XML)**: Formato SAT (futuro)

### Estructura de Datos Requerida (Excel/CSV)

| Columna | Descripción | Ejemplo |
|---------|-------------|---------|
| `cuenta` | Número de cuenta contable | 11000001 |
| `descripcion` | Descripción de la cuenta | Caja |
| `naturaleza` | D (Deudora) o A (Acreedora) | D |
| `saldo_inicial` | Saldo inicial del período | 10000.00 |
| `debe` | Movimientos al debe | 5000.00 |
| `haber` | Movimientos al haber | 2000.00 |

## 🛠️ Instalación

### Prerrequisitos
- Python 3.8+
- pip

### Instalación Rápida

1. **Clonar el repositorio**
   ```bash
   git clone https://github.com/eduardoayalasoto/centrocfdi-contabilidadelectronica.git
   cd centrocfdi-contabilidadelectronica
   ```

2. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

3. **Ejecutar migraciones**
   ```bash
   python manage.py migrate
   ```

4. **Crear superusuario** (opcional)
   ```bash
   python manage.py createsuperuser
   ```

5. **Iniciar servidor**
   ```bash
   python manage.py runserver
   ```

6. **Acceder a la aplicación**
   - Aplicación principal: http://localhost:8000
   - Panel de administración: http://localhost:8000/admin

## 📚 Uso

### 1. Registrar una Empresa
- Accede a "Empresas" → "Nueva Empresa"
- Ingresa el nombre y RFC de la empresa
- El RFC debe tener 12 (persona moral) o 13 (persona física) caracteres

### 2. Subir Archivo
- Ve a "Subir Archivo"
- Selecciona la empresa
- Elige el tipo de archivo
- Especifica el período (año y mes)
- Sube tu archivo Excel, CSV o XML

### 3. Procesar y Descargar
- El sistema procesará automáticamente el archivo
- Revisa el log de procesamiento en la página de detalles
- Descarga el archivo transformado en formato XML SAT

## 🏗️ Arquitectura

### Modelos Principales
- **Company**: Gestión de empresas y sus RFC
- **AccountingFile**: Archivos de contabilidad con metadatos
- **TransformationLog**: Logs detallados de procesamiento

### Componentes Clave
- **AccountingTransformer**: Motor de transformación de archivos
- **Forms**: Validación de datos de entrada
- **Templates**: Interface de usuario responsive
- **Admin**: Panel de administración Django

### Tecnologías Utilizadas
- **Django 5.2**: Framework web
- **Pandas**: Procesamiento de datos
- **lxml**: Manejo de XML
- **openpyxl**: Lectura de archivos Excel
- **Bootstrap 5**: Interface de usuario

## 🔧 Desarrollo

### Estructura del Proyecto
```
centrocfdi-contabilidadelectronica/
├── accounting/                 # App principal
│   ├── models.py              # Modelos de datos
│   ├── views.py               # Lógica de vistas
│   ├── forms.py               # Formularios
│   ├── transformations.py     # Motor de transformación
│   ├── admin.py               # Configuración admin
│   └── templates/             # Plantillas HTML
├── contabilidad_electronica/  # Configuración del proyecto
├── media/                     # Archivos subidos
├── static/                    # Archivos estáticos
└── requirements.txt           # Dependencias
```

### Extender Funcionalidad

#### Agregar Nuevo Tipo de Transformación
1. Extender `FILE_TYPES` en `models.py`
2. Implementar método de transformación en `transformations.py`
3. Actualizar formularios y templates según sea necesario

#### Personalizar Validaciones
- Modificar `forms.py` para validaciones adicionales
- Extender `clean_*` methods para reglas específicas

## 📊 Ejemplo de Transformación

### Entrada (CSV):
```csv
cuenta,descripcion,naturaleza,saldo_inicial,debe,haber
11000001,Caja,D,10000.00,5000.00,2000.00
12000001,Clientes,D,25000.00,12000.00,5000.00
```

### Salida (XML SAT):
```xml
<?xml version="1.0" encoding="UTF-8"?>
<BCE:Balanza xmlns:BCE="http://www.sat.gob.mx/esquemas/ContabilidadE/1_3/BalanzaComprobacion"
             Version="1.3" RFC="ECO123456T1A" Mes="01" Ano="2025">
  <BCE:Ctas>
    <BCE:Cuenta NumCta="11000001" Desc="Caja" 
                SaldoIni="10000.00" Debe="5000.00" 
                Haber="2000.00" SaldoFin="13000.00"/>
    <BCE:Cuenta NumCta="12000001" Desc="Clientes" 
                SaldoIni="25000.00" Debe="12000.00" 
                Haber="5000.00" SaldoFin="32000.00"/>
  </BCE:Ctas>
</BCE:Balanza>
```

## 🔒 Seguridad

- Validación de tipos de archivo
- Límite de tamaño de archivo (50MB)
- Validación de RFC mexicano
- Sanitización de datos de entrada
- Protección CSRF habilitada

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Agrega nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver `LICENSE` para más detalles.

## 📞 Soporte

Para soporte y preguntas:
- Abrir un [Issue](https://github.com/eduardoayalasoto/centrocfdi-contabilidadelectronica/issues)
- Revisar la documentación en el código
- Consultar los logs de transformación en la aplicación

## 🎯 Roadmap

- [ ] Soporte para Catálogo de Cuentas XML
- [ ] Soporte para Pólizas del Período XML
- [ ] Integración con APIs del SAT
- [ ] Exportación a diferentes formatos
- [ ] Reportes y analytics
- [ ] API REST para integración
- [ ] Procesamiento en background con Celery