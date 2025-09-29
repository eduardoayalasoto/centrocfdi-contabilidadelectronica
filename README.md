# Sistema de Contabilidad Electrónica Mexicana

Aplicación Django especializada en los esquemas SAT 1.3 para Catálogo de Cuentas, Balanza de Comprobación y Pólizas del periodo.
El sistema recibe layouts en XLSX/CSV, valida contra el catálogo oficial, genera XML válidos contra los XSD locales y sella
automáticamente cuando la empresa cuenta con su Certificado de Sello Digital (CSD).

## 🚀 Características principales
- **Flujo completo por módulo**: carga, validación, previsualización, generación y sellado de XML para Catálogo, Balanza y Pólizas.
- **Layouts descargables SoftUI**: plantillas XLSX con instrucciones y ejemplos pre cargados con el catálogo de códigos agrupadores.
- **Gestión de empresas y CSD**: almacenamiento cifrado de certificados, extracción de número de certificado y generación de sello SHA-256.
- **Bitácora de procesos**: registro con emojis del resultado de cada procesamiento y exportación rápida.
- **UI SoftUI en español**: sidebar, tarjetas y alertas enriquecidas con emojis para guiar al usuario.

## 📂 Estructura del proyecto
```
centrocfdi-contabilidadelectronica/
├── app_core/                 # Configuración Django + enrutamiento
├── assets/                   # XSD oficiales, catálogo SAT y ejemplos
├── common/                   # Utilidades reutilizables (layouts de Excel)
├── cont_electronica/         # Dominio, servicios, vistas y plantillas SoftUI
│   ├── domain/               # Objetos/errores de dominio
│   ├── forms/                # Formularios de empresas y cargas
│   ├── management/           # Comandos (e.g. precarga código agrupador)
│   ├── services/             # Lógica de ingestión, validación, XML y CSD
│   ├── static/               # Assets SoftUI locales
│   ├── templates/            # Vistas SoftUI por módulo
│   └── views/                # CBVs y helpers para cada flujo SAT
├── layouts/                  # Layouts generados dinámicamente (opcional)
├── scripts/                  # Utilidades adicionales
├── tests/                    # Pruebas de salud, XSD y catálogo
└── manage.py                 # Entrada de comandos Django
```

## 🛠️ Requisitos
- Python 3.12+
- Dependencias listadas en `requirements.txt`

## ⚙️ Configuración
1. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```
2. **Configurar variables en `.env`**
   ```env
   DJANGO_SECRET_KEY=super-secreto
   DJANGO_DEBUG=1
   DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
   CSD_ENCRYPTION_KEY=32bytesparacifrarinformacion
   ```
3. **Aplicar migraciones**
   ```bash
   python manage.py migrate
   ```
4. **Crear superusuario (opcional)**
   ```bash
   python manage.py createsuperuser
   ```
5. **Iniciar servidor**
   ```bash
   python manage.py runserver
   ```

## 🧭 Módulos principales
- **Empresas**: alta/edición y carga de CSD; extracción automática de número de certificado.
- **Layouts e instrucciones**: descarga de plantillas XLSX con instrucciones y ejemplos.
- **Catálogo de cuentas**: valida RFC, mes/año y claves del catálogo SAT; genera XML `Catalogo` v1.3 y los sella.
- **Balanza de comprobación**: controla aritmética de saldos y corresponde NumCta ↔ CodAgrup; exporta XML v1.3.
- **Pólizas y auxiliares**: construye XML de pólizas, auxiliar de folios y cuentas conforme al estándar SAT.
- **Bitácora**: tabla filtrable con estado (✅/⚠️/❌) y totales de cada proceso.

## ✅ Pruebas
Ejecuta toda la suite (incluye validaciones XSD y catálogo):
```bash
python manage.py test
```

## 📄 Licencia
Proyecto distribuido bajo la licencia MIT.
