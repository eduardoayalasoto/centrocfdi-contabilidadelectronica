from django import forms
from .models import Company, AccountingFile
import datetime


class CompanyForm(forms.ModelForm):
    """Formulario para crear/editar empresas"""
    
    class Meta:
        model = Company
        fields = ['name', 'rfc']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre de la empresa'
            }),
            'rfc': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'RFC (ej: ABC123456T1A)',
                'maxlength': '13'
            })
        }
    
    def clean_rfc(self):
        rfc = self.cleaned_data.get('rfc', '').upper().strip()
        if len(rfc) not in [12, 13]:
            raise forms.ValidationError("El RFC debe tener 12 o 13 caracteres")
        return rfc


class AccountingFileUploadForm(forms.ModelForm):
    """Formulario para subir archivos de contabilidad"""
    
    class Meta:
        model = AccountingFile
        fields = ['company', 'file_type', 'original_file', 'period_year', 'period_month']
        widgets = {
            'company': forms.Select(attrs={'class': 'form-control'}),
            'file_type': forms.Select(attrs={'class': 'form-control'}),
            'original_file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.xml,.xlsx,.xls,.csv'
            }),
            'period_year': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '2014',
                'max': str(datetime.datetime.now().year),
                'value': str(datetime.datetime.now().year)
            }),
            'period_month': forms.Select(
                choices=[(i, f'{i:02d}') for i in range(1, 13)],
                attrs={'class': 'form-control'}
            )
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['company'].empty_label = "Seleccione una empresa..."
        self.fields['file_type'].empty_label = "Seleccione el tipo de archivo..."
        
        # Establecer mes actual por defecto
        if not self.instance.pk:
            self.fields['period_month'].initial = datetime.datetime.now().month
    
    def clean_original_file(self):
        file = self.cleaned_data.get('original_file')
        if file:
            # Validar tamaño del archivo (máximo 50MB)
            if file.size > 50 * 1024 * 1024:
                raise forms.ValidationError("El archivo es demasiado grande. Máximo 50MB.")
            
            # Validar extensión del archivo
            valid_extensions = ['.xml', '.xlsx', '.xls', '.csv']
            file_extension = file.name.lower().split('.')[-1]
            if f'.{file_extension}' not in valid_extensions:
                raise forms.ValidationError("Tipo de archivo no válido. Use XML, Excel o CSV.")
        
        return file
    
    def clean(self):
        cleaned_data = super().clean()
        file_type = cleaned_data.get('file_type')
        original_file = cleaned_data.get('original_file')
        
        if file_type and original_file:
            file_extension = original_file.name.lower().split('.')[-1]
            
            # Validar correspondencia entre tipo de archivo y extensión
            if file_type in ['XML', 'BALANZA', 'POLIZA', 'AUXILIAR'] and file_extension != 'xml':
                raise forms.ValidationError("Los archivos XML deben tener extensión .xml")
            elif file_type == 'EXCEL' and file_extension not in ['xlsx', 'xls']:
                raise forms.ValidationError("Los archivos Excel deben tener extensión .xlsx o .xls")
            elif file_type == 'CSV' and file_extension != 'csv':
                raise forms.ValidationError("Los archivos CSV deben tener extensión .csv")
        
        return cleaned_data