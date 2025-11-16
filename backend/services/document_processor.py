"""
Document Processor - Procesa PDF, Excel, CSV como fuente de información
"""
import pdfplumber
import pandas as pd
from typing import Dict, List, Optional, Any
from pathlib import Path
import json
from io import BytesIO

from config import logger


class DocumentProcessor:
    """Procesa documentos (PDF, Excel, CSV) para extraer información"""
    
    def __init__(self):
        self.supported_formats = {
            '.pdf': self._process_pdf,
            '.xlsx': self._process_excel,
            '.xls': self._process_excel,
            '.csv': self._process_csv,
            '.txt': self._process_text,
        }
    
    async def process_document(
        self,
        file_path: str,
        file_content: Optional[bytes] = None
    ) -> Dict[str, Any]:
        """
        Procesa un documento y extrae información
        
        Args:
            file_path: Ruta del archivo
            file_content: Contenido del archivo (opcional)
        
        Returns:
            Dict con información extraída
        """
        try:
            file_ext = Path(file_path).suffix.lower()
            
            if file_ext not in self.supported_formats:
                raise ValueError(f"Formato no soportado: {file_ext}")
            
            processor = self.supported_formats[file_ext]
            
            if file_content:
                result = await processor(file_content=file_content)
            else:
                result = await processor(file_path=file_path)
            
            logger.info(f"✅ Documento procesado: {file_path}")
            return result
        
        except Exception as e:
            logger.error(f"❌ Error procesando documento: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "file_path": file_path
            }
    
    async def _process_pdf(
        self,
        file_path: Optional[str] = None,
        file_content: Optional[bytes] = None
    ) -> Dict[str, Any]:
        """Procesa archivo PDF"""
        try:
            if file_content:
                pdf_file = BytesIO(file_content)
                pdf = pdfplumber.open(pdf_file)
            else:
                pdf = pdfplumber.open(file_path)
            
            text_content = []
            tables = []
            
            for page in pdf.pages:
                # Extraer texto
                text = page.extract_text()
                if text:
                    text_content.append(text)
                
                # Extraer tablas
                page_tables = page.extract_tables()
                if page_tables:
                    tables.extend(page_tables)
            
            pdf.close()
            
            # Resumir información importante
            full_text = "\n".join(text_content)
            summary = self._extract_key_info(full_text)
            
            return {
                "success": True,
                "type": "pdf",
                "pages": len(pdf.pages) if hasattr(pdf, 'pages') else 0,
                "text": full_text[:5000],  # Primeros 5000 caracteres
                "full_text": full_text,
                "tables": tables[:5],  # Primeras 5 tablas
                "summary": summary,
                "metadata": {
                    "total_tables": len(tables),
                    "text_length": len(full_text)
                }
            }
        
        except Exception as e:
            logger.error(f"Error procesando PDF: {str(e)}")
            raise
    
    async def _process_excel(
        self,
        file_path: Optional[str] = None,
        file_content: Optional[bytes] = None
    ) -> Dict[str, Any]:
        """Procesa archivo Excel"""
        try:
            if file_content:
                excel_file = BytesIO(file_content)
                df_dict = pd.read_excel(excel_file, sheet_name=None)
            else:
                df_dict = pd.read_excel(file_path, sheet_name=None)
            
            sheets_data = {}
            summary = {}
            
            for sheet_name, df in df_dict.items():
                # Convertir a dict
                data = df.to_dict('records')
                
                # Resumir columnas numéricas
                numeric_cols = df.select_dtypes(include=['number']).columns
                numeric_summary = {}
                for col in numeric_cols:
                    numeric_summary[col] = {
                        "sum": float(df[col].sum()),
                        "mean": float(df[col].mean()),
                        "min": float(df[col].min()),
                        "max": float(df[col].max())
                    }
                
                sheets_data[sheet_name] = {
                    "rows": len(df),
                    "columns": list(df.columns),
                    "data": data[:100],  # Primeras 100 filas
                    "numeric_summary": numeric_summary
                }
                
                summary[sheet_name] = {
                    "rows": len(df),
                    "columns": len(df.columns),
                    "has_numeric": len(numeric_cols) > 0
                }
            
            return {
                "success": True,
                "type": "excel",
                "sheets": sheets_data,
                "summary": summary,
                "total_sheets": len(df_dict)
            }
        
        except Exception as e:
            logger.error(f"Error procesando Excel: {str(e)}")
            raise
    
    async def _process_csv(
        self,
        file_path: Optional[str] = None,
        file_content: Optional[bytes] = None
    ) -> Dict[str, Any]:
        """Procesa archivo CSV"""
        try:
            if file_content:
                csv_file = BytesIO(file_content)
                df = pd.read_csv(csv_file)
            else:
                df = pd.read_csv(file_path)
            
            # Convertir a dict
            data = df.to_dict('records')
            
            # Resumir columnas numéricas
            numeric_cols = df.select_dtypes(include=['number']).columns
            numeric_summary = {}
            for col in numeric_cols:
                numeric_summary[col] = {
                    "sum": float(df[col].sum()),
                    "mean": float(df[col].mean()),
                    "min": float(df[col].min()),
                    "max": float(df[col].max())
                }
            
            return {
                "success": True,
                "type": "csv",
                "rows": len(df),
                "columns": list(df.columns),
                "data": data[:100],  # Primeras 100 filas
                "numeric_summary": numeric_summary,
                "summary": {
                    "total_rows": len(df),
                    "total_columns": len(df.columns),
                    "has_numeric": len(numeric_cols) > 0
                }
            }
        
        except Exception as e:
            logger.error(f"Error procesando CSV: {str(e)}")
            raise
    
    async def _process_text(
        self,
        file_path: Optional[str] = None,
        file_content: Optional[bytes] = None
    ) -> Dict[str, Any]:
        """Procesa archivo de texto"""
        try:
            if file_content:
                content = file_content.decode('utf-8')
            else:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            
            summary = self._extract_key_info(content)
            
            return {
                "success": True,
                "type": "text",
                "content": content,
                "summary": summary,
                "length": len(content)
            }
        
        except Exception as e:
            logger.error(f"Error procesando texto: {str(e)}")
            raise
    
    def _extract_key_info(self, text: str) -> Dict[str, Any]:
        """Extrae información clave del texto"""
        text_lower = text.lower()
        
        # Buscar montos
        import re
        amounts = re.findall(r'(\d+(?:\.\d+)?)\s*(?:bs|bolivianos|bs\.|usd|\$)', text_lower)
        
        # Buscar fechas
        dates = re.findall(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', text)
        
        # Buscar palabras clave
        keywords = {
            "presupuesto": "presupuesto" in text_lower,
            "gastos": "gasto" in text_lower or "gastos" in text_lower,
            "ingresos": "ingreso" in text_lower or "ingresos" in text_lower,
            "ventas": "venta" in text_lower or "ventas" in text_lower,
            "inventario": "inventario" in text_lower,
        }
        
        return {
            "amounts_mentioned": list(set(amounts)),
            "dates_mentioned": list(set(dates)),
            "keywords": {k: v for k, v in keywords.items() if v},
            "word_count": len(text.split()),
            "has_financial_data": any(keywords.values())
        }
    
    def get_document_summary_for_agent(self, doc_data: Dict[str, Any]) -> str:
        """
        Genera resumen del documento para que el agente lo use como contexto
        
        Args:
            doc_data: Datos del documento procesado
        
        Returns:
            Resumen en texto para el agente
        """
        if not doc_data.get("success"):
            return "Documento no procesado correctamente"
        
        doc_type = doc_data.get("type", "unknown")
        summary_parts = []
        
        if doc_type == "pdf":
            summary_parts.append(f"PDF con {doc_data.get('pages', 0)} páginas")
            if doc_data.get("summary"):
                summary_parts.append(f"Información clave: {doc_data['summary']}")
        
        elif doc_type in ["excel", "csv"]:
            if doc_type == "excel":
                summary_parts.append(f"Excel con {doc_data.get('total_sheets', 0)} hojas")
            else:
                summary_parts.append(f"CSV con {doc_data.get('rows', 0)} filas")
            
            if doc_data.get("numeric_summary"):
                summary_parts.append("Datos numéricos encontrados")
        
        elif doc_type == "text":
            summary_parts.append(f"Texto con {doc_data.get('length', 0)} caracteres")
            if doc_data.get("summary"):
                summary_parts.append(f"Resumen: {doc_data['summary']}")
        
        return ". ".join(summary_parts) if summary_parts else "Documento procesado"


# Instancia global
document_processor = DocumentProcessor()



