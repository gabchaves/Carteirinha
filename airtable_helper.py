import os
from pyairtable import Api, Table
import requests
import tempfile
from typing import Optional, Dict, Any, Union
import streamlit as st

class AirtableHelper:
    """Helper class for Airtable operations"""
    
    def __init__(self):
        """Initialize Airtable connection"""
        self.api_key = os.getenv("AIRTABLE_API_KEY", "")
        self.base_id = os.getenv("AIRTABLE_BASE_ID", "")
        self.table_name = os.getenv("AIRTABLE_TABLE_NAME", "Cadastros")
        
        self.api = None
        self.table = None
        
        if self.api_key and self.base_id:
            try:
                self.api = Api(self.api_key)
                self.table = Table(self.api_key, self.base_id, self.table_name)
            except Exception as e:
                st.warning(f"Erro ao conectar com Airtable: {str(e)}")
                self.api = None
                self.table = None
    
    def is_connected(self) -> bool:
        """Check if Airtable connection is available"""
        return self.api is not None and self.table is not None
    
    def create_record(self, form_data: Dict[str, Any], image_bytes: bytes) -> Optional[str]:
        """
        Create a new record in Airtable with form data and image attachment
        
        Args:
            form_data: Dictionary with form fields
            image_bytes: Image data as bytes
            
        Returns:
            Record ID if successful, None otherwise
        """
        if not self.is_connected():
            return None
        
        try:
            # First, create the record without the image
            record_data = {
                "nome_completo": form_data["nome_completo"],
                "cpf": form_data["cpf"],
                "telefone": form_data["telefone"],
                "bairro": form_data["bairro"],
                "redes_sociais": form_data.get("redes_sociais", ""),
                "artesanatos": form_data["artesanatos"],
                "numero_cadastro": form_data.get("numero_cadastro", ""),
                "data_cadastro": self._get_current_date()
            }
            
            # Create record
            if self.table is not None:
                record = self.table.create(record_data)
                record_id = record['id']
            else:
                return None
            
            # Upload image as attachment
            if image_bytes:
                attachment_url = self._upload_image_attachment(record_id, image_bytes, form_data["nome_completo"])
                if attachment_url and self.table is not None:
                    # Update record with image attachment
                    self.table.update(record_id, {
                        "carteirinha_image": [{"url": attachment_url}]
                    })
            
            return record_id
            
        except Exception as e:
            st.error(f"Erro ao criar registro no Airtable: {str(e)}")
            return None
    
    def get_record(self, record_id: str) -> Optional[Union[Dict[str, Any], Any]]:
        """
        Get a specific record by ID
        
        Args:
            record_id: Airtable record ID
            
        Returns:
            Record data if found, None otherwise
        """
        if not self.is_connected():
            return None
        
        try:
            if self.table is not None:
                record = self.table.get(record_id)
                return record
            return None
        except Exception as e:
            st.error(f"Erro ao buscar registro: {str(e)}")
            return None
    
    def update_record(self, record_id: str, data: Dict[str, Any]) -> bool:
        """
        Update an existing record
        
        Args:
            record_id: Airtable record ID
            data: Data to update
            
        Returns:
            True if successful, False otherwise
        """
        if not self.is_connected():
            return False
        
        try:
            if self.table is not None:
                self.table.update(record_id, data)
                return True
            return False
        except Exception as e:
            st.error(f"Erro ao atualizar registro: {str(e)}")
            return False
    
    def _upload_image_attachment(self, record_id: str, image_bytes: bytes, filename_prefix: str) -> Optional[str]:
        """
        Upload image as attachment to Airtable
        
        Note: This is a simplified implementation. In production, you would need to:
        1. Upload the image to a public hosting service (AWS S3, Cloudinary, etc.)
        2. Return the public URL for Airtable attachment
        
        For development/testing, this returns a placeholder URL.
        
        Args:
            record_id: Airtable record ID
            image_bytes: Image data as bytes
            filename_prefix: Prefix for filename
            
        Returns:
            Public URL of uploaded image, or None if failed
        """
        try:
            # Save image temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
                tmp_file.write(image_bytes)
                tmp_file_path = tmp_file.name
            
            # In a real implementation, you would upload to a public service
            # For now, we'll create a placeholder URL
            # You need to implement actual file upload to a public hosting service
            
            # Example placeholder (replace with actual upload service):
            placeholder_url = f"https://your-hosting-service.com/uploads/{record_id}_{filename_prefix.replace(' ', '_')}.jpg"
            
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
            # Return placeholder URL
            # In production, implement actual upload and return real URL
            return placeholder_url
            
        except Exception as e:
            st.error(f"Erro ao fazer upload da imagem: {str(e)}")
            return None
    
    def _get_current_date(self) -> str:
        """Get current date in ISO format"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def list_records(self, max_records: int = 100) -> list:
        """
        List records from the table
        
        Args:
            max_records: Maximum number of records to return
            
        Returns:
            List of records
        """
        if not self.is_connected():
            return []
        
        try:
            if self.table is not None:
                records = self.table.all(max_records=max_records)
                return records
            return []
        except Exception as e:
            st.error(f"Erro ao listar registros: {str(e)}")
            return []
    
    def search_records(self, search_field: str, search_value: str) -> list:
        """
        Search records by field value
        
        Args:
            search_field: Field to search in
            search_value: Value to search for
            
        Returns:
            List of matching records
        """
        if not self.is_connected():
            return []
        
        try:
            if self.table is not None:
                formula = f"{{{search_field}}} = '{search_value}'"
                records = self.table.all(formula=formula)
                return records
            return []
        except Exception as e:
            st.error(f"Erro ao buscar registros: {str(e)}")
            return []
