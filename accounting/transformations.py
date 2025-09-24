import pandas as pd
import xml.etree.ElementTree as ET
from xml.dom import minidom
import xmltodict
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from .models import TransformationLog
import os
import tempfile
from datetime import datetime


class AccountingTransformer:
    """Clase para transformar archivos de contabilidad electrónica mexicana"""
    
    def __init__(self, accounting_file):
        self.accounting_file = accounting_file
        self.company = accounting_file.company
        self.file_type = accounting_file.file_type
        
    def transform(self):
        """Método principal para transformar archivos"""
        try:
            if self.file_type == 'EXCEL':
                return self._transform_excel_to_xml()
            elif self.file_type == 'CSV':
                return self._transform_csv_to_xml()
            elif self.file_type in ['XML', 'BALANZA', 'POLIZA', 'AUXILIAR']:
                return self._validate_and_transform_xml()
            else:
                return {
                    'success': False,
                    'error': f'Tipo de archivo no soportado: {self.file_type}'
                }
        except Exception as e:
            return {
                'success': False,
                'error': f'Error durante la transformación: {str(e)}'
            }
    
    def _log_step(self, step, message, is_error=False):
        """Registrar paso en el log"""
        TransformationLog.objects.create(
            accounting_file=self.accounting_file,
            step=step,
            message=message,
            is_error=is_error
        )
    
    def _transform_excel_to_xml(self):
        """Transformar archivo Excel a XML de contabilidad electrónica"""
        self._log_step('LECTURA_EXCEL', 'Leyendo archivo Excel...')
        
        try:
            # Leer archivo Excel
            df = pd.read_excel(self.accounting_file.original_file.path)
            self._log_step('LECTURA_EXCEL', f'Archivo leído: {len(df)} registros')
            
            # Validar columnas requeridas
            required_columns = ['cuenta', 'descripcion', 'naturaleza', 'saldo_inicial', 'debe', 'haber']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                return {
                    'success': False,
                    'error': f'Columnas faltantes en Excel: {", ".join(missing_columns)}'
                }
            
            # Generar XML de Balanza de Comprobación
            xml_content = self._generate_balanza_xml(df)
            
            # Guardar archivo transformado
            filename = f"balanza_{self.company.rfc}_{self.accounting_file.period_year}_{self.accounting_file.period_month:02d}.xml"
            transformed_file = ContentFile(xml_content.encode('utf-8'), name=filename)
            
            self._log_step('GENERACION_XML', 'XML de Balanza de Comprobación generado exitosamente')
            
            return {
                'success': True,
                'transformed_file': transformed_file
            }
            
        except Exception as e:
            self._log_step('ERROR_EXCEL', f'Error procesando Excel: {str(e)}', is_error=True)
            raise
    
    def _transform_csv_to_xml(self):
        """Transformar archivo CSV a XML de contabilidad electrónica"""
        self._log_step('LECTURA_CSV', 'Leyendo archivo CSV...')
        
        try:
            # Leer archivo CSV
            df = pd.read_csv(self.accounting_file.original_file.path, encoding='utf-8')
            self._log_step('LECTURA_CSV', f'Archivo CSV leído: {len(df)} registros')
            
            # Validar columnas requeridas
            required_columns = ['cuenta', 'descripcion', 'naturaleza', 'saldo_inicial', 'debe', 'haber']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                return {
                    'success': False,
                    'error': f'Columnas faltantes en CSV: {", ".join(missing_columns)}'
                }
            
            # Generar XML de Balanza de Comprobación
            xml_content = self._generate_balanza_xml(df)
            
            # Guardar archivo transformado
            filename = f"balanza_{self.company.rfc}_{self.accounting_file.period_year}_{self.accounting_file.period_month:02d}.xml"
            transformed_file = ContentFile(xml_content.encode('utf-8'), name=filename)
            
            self._log_step('GENERACION_XML', 'XML de Balanza de Comprobación generado exitosamente')
            
            return {
                'success': True,
                'transformed_file': transformed_file
            }
            
        except Exception as e:
            self._log_step('ERROR_CSV', f'Error procesando CSV: {str(e)}', is_error=True)
            raise
    
    def _validate_and_transform_xml(self):
        """Validar y transformar archivo XML existente"""
        self._log_step('VALIDACION_XML', 'Validando archivo XML...')
        
        try:
            # Leer y parsear XML
            with open(self.accounting_file.original_file.path, 'r', encoding='utf-8') as file:
                xml_content = file.read()
            
            # Validar que es un XML válido
            try:
                ET.fromstring(xml_content)
                self._log_step('VALIDACION_XML', 'XML válido')
            except ET.ParseError as e:
                return {
                    'success': False,
                    'error': f'XML inválido: {str(e)}'
                }
            
            # Para XML existentes, realizamos validación y mejoras
            improved_xml = self._improve_xml_format(xml_content)
            
            # Guardar archivo mejorado
            filename = f"mejorado_{self.company.rfc}_{self.accounting_file.period_year}_{self.accounting_file.period_month:02d}.xml"
            transformed_file = ContentFile(improved_xml.encode('utf-8'), name=filename)
            
            self._log_step('MEJORA_XML', 'XML mejorado y validado exitosamente')
            
            return {
                'success': True,
                'transformed_file': transformed_file
            }
            
        except Exception as e:
            self._log_step('ERROR_XML', f'Error procesando XML: {str(e)}', is_error=True)
            raise
    
    def _generate_balanza_xml(self, df):
        """Generar XML de Balanza de Comprobación según el estándar SAT"""
        
        # Crear elemento raíz
        BCE = ET.Element('BCE:Balanza')
        BCE.set('xmlns:BCE', 'http://www.sat.gob.mx/esquemas/ContabilidadE/1_3/BalanzaComprobacion')
        BCE.set('xmlns:xsi', 'http://www.w3.org/2001/XMLSchema-instance')
        BCE.set('xsi:schemaLocation', 'http://www.sat.gob.mx/esquemas/ContabilidadE/1_3/BalanzaComprobacion http://www.sat.gob.mx/esquemas/ContabilidadE/1_3/BalanzaComprobacion/BalanzaComprobacion_1_3.xsd')
        BCE.set('Version', '1.3')
        BCE.set('RFC', self.company.rfc)
        BCE.set('Mes', f'{self.accounting_file.period_month:02d}')
        BCE.set('Ano', str(self.accounting_file.period_year))
        BCE.set('TipoEnvio', 'N')  # N = Normal
        
        # Calcular totales
        total_debe = df['debe'].sum()
        total_haber = df['haber'].sum()
        
        # Agregar atributos de totales
        BCE.set('Saldo', 'D' if total_debe > total_haber else 'A')
        
        # Agregar cuentas
        ctas = ET.SubElement(BCE, 'BCE:Ctas')
        
        for _, row in df.iterrows():
            cuenta = ET.SubElement(ctas, 'BCE:Cuenta')
            cuenta.set('NumCta', str(row['cuenta']).zfill(8))  # Asegurar 8 dígitos
            cuenta.set('Desc', str(row['descripcion'])[:100])  # Máximo 100 caracteres
            cuenta.set('SaldoIni', f"{float(row['saldo_inicial']):.2f}")
            cuenta.set('Debe', f"{float(row['debe']):.2f}")
            cuenta.set('Haber', f"{float(row['haber']):.2f}")
            
            # Calcular saldo final
            saldo_final = float(row['saldo_inicial']) + float(row['debe']) - float(row['haber'])
            cuenta.set('SaldoFin', f"{saldo_final:.2f}")
        
        # Convertir a string XML con formato bonito
        rough_string = ET.tostring(BCE, 'utf-8')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ", encoding='UTF-8').decode('utf-8')
    
    def _improve_xml_format(self, xml_content):
        """Mejorar formato de XML existente"""
        try:
            # Parsear XML
            root = ET.fromstring(xml_content)
            
            # Reformatear con indentación
            rough_string = ET.tostring(root, 'utf-8')
            reparsed = minidom.parseString(rough_string)
            
            return reparsed.toprettyxml(indent="  ", encoding='UTF-8').decode('utf-8')
            
        except Exception as e:
            # Si hay error en el reformateo, devolver contenido original
            return xml_content