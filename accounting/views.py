from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse, Http404
from django.contrib import messages
from django.core.files.storage import default_storage
from django.utils import timezone
from .models import Company, AccountingFile, TransformationLog
from .forms import AccountingFileUploadForm, CompanyForm
from .transformations import AccountingTransformer
import logging
from common.excel import build_balanza_layout, build_catalog_layout, build_polizas_layout

logger = logging.getLogger(__name__)


def home(request):
    """Vista principal con resumen de archivos"""
    recent_files = AccountingFile.objects.select_related('company').order_by('-upload_date')[:10]
    companies = Company.objects.all()
    
    context = {
        'recent_files': recent_files,
        'companies': companies,
        'total_files': AccountingFile.objects.count(),
        'pending_files': AccountingFile.objects.filter(status='PENDING').count(),
        'completed_files': AccountingFile.objects.filter(status='COMPLETED').count(),
        'error_files': AccountingFile.objects.filter(status='ERROR').count(),
    }
    return render(request, 'accounting/home.html', context)


def company_list(request):
    """Lista de empresas"""
    companies = Company.objects.all().order_by('name')
    return render(request, 'accounting/company_list.html', {'companies': companies})


def company_create(request):
    """Crear nueva empresa"""
    if request.method == 'POST':
        form = CompanyForm(request.POST)
        if form.is_valid():
            company = form.save()
            messages.success(request, f'Empresa "{company.name}" creada exitosamente.')
            return redirect('company_list')
    else:
        form = CompanyForm()
    
    return render(request, 'accounting/company_form.html', {
        'form': form,
        'title': 'Crear Nueva Empresa'
    })


def file_upload(request):
    """Vista para subir archivos de contabilidad"""
    if request.method == 'POST':
        form = AccountingFileUploadForm(request.POST, request.FILES)
        if form.is_valid():
            accounting_file = form.save()
            messages.success(request, 'Archivo subido exitosamente. Iniciando procesamiento...')
            
            # Iniciar procesamiento en segundo plano (para producción usaríamos Celery)
            try:
                process_file(accounting_file.id)
            except Exception as e:
                logger.error(f"Error procesando archivo {accounting_file.id}: {str(e)}")
                accounting_file.status = 'ERROR'
                accounting_file.error_message = str(e)
                accounting_file.save()
            
            return redirect('file_detail', file_id=accounting_file.id)
    else:
        form = AccountingFileUploadForm()
    
    return render(request, 'accounting/file_upload.html', {'form': form})


def file_list(request):
    """Lista de archivos de contabilidad"""
    files = AccountingFile.objects.select_related('company').order_by('-upload_date')
    
    # Filtros
    company_id = request.GET.get('company')
    status = request.GET.get('status')
    file_type = request.GET.get('file_type')
    
    if company_id:
        files = files.filter(company_id=company_id)
    if status:
        files = files.filter(status=status)
    if file_type:
        files = files.filter(file_type=file_type)
    
    context = {
        'files': files,
        'companies': Company.objects.all(),
        'file_types': AccountingFile.FILE_TYPES,
        'status_choices': AccountingFile.STATUS_CHOICES,
        'current_filters': {
            'company': company_id,
            'status': status,
            'file_type': file_type,
        }
    }
    return render(request, 'accounting/file_list.html', context)


def file_detail(request, file_id):
    """Detalle de un archivo de contabilidad"""
    accounting_file = get_object_or_404(AccountingFile, id=file_id)
    logs = accounting_file.logs.all().order_by('-timestamp')
    
    return render(request, 'accounting/file_detail.html', {
        'file': accounting_file,
        'logs': logs
    })


def download_file(request, file_id, file_type):
    """Descargar archivo original o transformado"""
    accounting_file = get_object_or_404(AccountingFile, id=file_id)
    
    if file_type == 'original':
        file_field = accounting_file.original_file
        filename = f"original_{accounting_file.company.rfc}_{accounting_file.period_year}_{accounting_file.period_month:02d}"
    elif file_type == 'transformed':
        if not accounting_file.transformed_file:
            raise Http404("Archivo transformado no disponible")
        file_field = accounting_file.transformed_file
        filename = f"transformed_{accounting_file.company.rfc}_{accounting_file.period_year}_{accounting_file.period_month:02d}"
    else:
        raise Http404("Tipo de archivo no válido")
    
    try:
        response = HttpResponse(file_field.read(), content_type='application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    except FileNotFoundError:
        raise Http404("Archivo no encontrado")


def process_file(file_id):
    """Procesar archivo de contabilidad (función auxiliar)"""
    try:
        accounting_file = AccountingFile.objects.get(id=file_id)
        accounting_file.status = 'PROCESSING'
        accounting_file.save()
        
        # Crear log inicial
        TransformationLog.objects.create(
            accounting_file=accounting_file,
            step='INICIO',
            message='Iniciando procesamiento del archivo'
        )
        
        # Inicializar transformador
        transformer = AccountingTransformer(accounting_file)
        
        # Procesar archivo
        result = transformer.transform()
        
        if result['success']:
            accounting_file.status = 'COMPLETED'
            accounting_file.processed_date = timezone.now()
            accounting_file.transformed_file = result['transformed_file']
            
            TransformationLog.objects.create(
                accounting_file=accounting_file,
                step='COMPLETADO',
                message='Archivo procesado exitosamente'
            )
        else:
            accounting_file.status = 'ERROR'
            accounting_file.error_message = result['error']
            
            TransformationLog.objects.create(
                accounting_file=accounting_file,
                step='ERROR',
                message=result['error'],
                is_error=True
            )
        
        accounting_file.save()
        
    except Exception as e:
        logger.error(f"Error procesando archivo {file_id}: {str(e)}")
        try:
            accounting_file = AccountingFile.objects.get(id=file_id)
            accounting_file.status = 'ERROR'
            accounting_file.error_message = str(e)
            accounting_file.save()
            
            TransformationLog.objects.create(
                accounting_file=accounting_file,
                step='ERROR_SISTEMA',
                message=f'Error del sistema: {str(e)}',
                is_error=True
            )
        except:
            pass


def api_file_status(request, file_id):
    """API para obtener el estado de un archivo"""
    try:
        accounting_file = AccountingFile.objects.get(id=file_id)
        return JsonResponse({
            'status': accounting_file.status,
            'processed_date': accounting_file.processed_date.isoformat() if accounting_file.processed_date else None,
            'error_message': accounting_file.error_message,
            'has_transformed_file': bool(accounting_file.transformed_file)
        })
    except AccountingFile.DoesNotExist:
        return JsonResponse({'error': 'Archivo no encontrado'}, status=404)


def _excel_layout_response(builder, filename: str) -> HttpResponse:
    """Helper to build an Excel layout response."""

    # Each ``builder`` returns a ``BytesIO`` positioned at the beginning of the
    # generated workbook.  We keep the helper tiny so the three views below stay
    # easy to read and, more importantly, straightforward to unit test.
    layout_io = builder()
    response = HttpResponse(
        layout_io.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def catalogo_layout(request):
    """Descarga del layout del catálogo de cuentas."""
    return _excel_layout_response(build_catalog_layout, 'layout_catalogo.xlsx')


def balanza_layout(request):
    """Descarga del layout de la balanza de comprobación."""
    return _excel_layout_response(build_balanza_layout, 'layout_balanza.xlsx')


def polizas_layout(request):
    """Descarga del layout de pólizas."""
    return _excel_layout_response(build_polizas_layout, 'layout_polizas.xlsx')
