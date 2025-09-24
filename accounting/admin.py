from django.contrib import admin
from .models import Company, AccountingFile, TransformationLog


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'rfc', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'rfc']
    readonly_fields = ['created_at', 'updated_at']


class TransformationLogInline(admin.TabularInline):
    model = TransformationLog
    extra = 0
    readonly_fields = ['step', 'message', 'timestamp', 'is_error']
    can_delete = False


@admin.register(AccountingFile)
class AccountingFileAdmin(admin.ModelAdmin):
    list_display = ['company', 'file_type', 'status', 'period_year', 'period_month', 'upload_date']
    list_filter = ['file_type', 'status', 'period_year', 'upload_date']
    search_fields = ['company__name', 'company__rfc']
    readonly_fields = ['id', 'upload_date', 'processed_date']
    inlines = [TransformationLogInline]
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('id', 'company', 'file_type', 'status')
        }),
        ('Archivos', {
            'fields': ('original_file', 'transformed_file')
        }),
        ('Período', {
            'fields': ('period_year', 'period_month')
        }),
        ('Fechas', {
            'fields': ('upload_date', 'processed_date')
        }),
        ('Errores', {
            'fields': ('error_message',),
            'classes': ('collapse',)
        }),
    )


@admin.register(TransformationLog)
class TransformationLogAdmin(admin.ModelAdmin):
    list_display = ['accounting_file', 'step', 'timestamp', 'is_error']
    list_filter = ['is_error', 'timestamp', 'step']
    search_fields = ['accounting_file__company__name', 'step', 'message']
    readonly_fields = ['accounting_file', 'step', 'message', 'timestamp', 'is_error']
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
