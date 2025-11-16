"""
Gemini Client Configuration
"""
import google.generativeai as genai
from typing import Optional, Dict, List
import json

from config import settings, logger


class GeminiClient:
    """Cliente para interactuar con Gemini API"""
    
    def __init__(self):
        # Configurar API key
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        # Modelo a usar
        self.model_name = "gemini-2.5-pro"
        
        # Configuración de generación
        self.generation_config = {
            "temperature": 0.7,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 2048,
        }
        
        # Configuración de seguridad
        self.safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_MEDIUM_AND_ABOVE"
            }
        ]
    
    def create_model(self, system_instruction: Optional[str] = None):
        """
        Crea instancia del modelo
        
        Args:
            system_instruction: Instrucción del sistema (rol del agente)
        
        Returns:
            GenerativeModel instance
        """
        try:
            model = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings,
                system_instruction=system_instruction
            )
            
            return model
        
        except Exception as e:
            logger.error(f"Error creando modelo Gemini: {str(e)}")
            raise
    
    async def generate_content(self, prompt: str, system_instruction: Optional[str] = None) -> str:
        """
        Genera contenido con Gemini
        
        Args:
            prompt: Prompt del usuario
            system_instruction: Instrucción del sistema
        
        Returns:
            Texto generado
        """
        try:
            model = self.create_model(system_instruction)
            response = model.generate_content(prompt)
            
            return response.text
        
        except Exception as e:
            logger.error(f"Error generando contenido: {str(e)}")
            return f"Error: {str(e)}"
    
    async def generate_with_functions(self, prompt: str, functions: List[Dict],
                                     system_instruction: Optional[str] = None) -> Dict:
        """
        Genera contenido con function calling
        
        Args:
            prompt: Prompt del usuario
            functions: Lista de funciones disponibles
            system_instruction: Instrucción del sistema
        
        Returns:
            Dict con respuesta y llamadas de función
        """
        try:
            model = self.create_model(system_instruction)
            
            # Configurar herramientas (function calling)
            tools = [{"function_declarations": functions}] if functions else None
            
            # Generar respuesta
            response = model.generate_content(
                prompt,
                tools=tools
            )
            
            # Procesar respuesta
            result = {
                "text": "",
                "function_calls": []
            }
            
            # Extraer texto y llamadas de función
            for part in response.parts:
                if hasattr(part, "text"):
                    result["text"] += part.text
                elif hasattr(part, "function_call"):
                    result["function_calls"].append({
                        "name": part.function_call.name,
                        "args": dict(part.function_call.args)
                    })
            
            return result
        
        except Exception as e:
            logger.error(f"Error con function calling: {str(e)}")
            return {
                "text": f"Error: {str(e)}",
                "function_calls": []
            }


# Instancia global
gemini_client = GeminiClient()


