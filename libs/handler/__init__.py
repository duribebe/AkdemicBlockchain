"""
Módulo de handlers para la API.
Contiene todos los controladores para los diferentes recursos.
"""

from .base_handler import BaseHandler
from .certificates_handler import CertificatesHandler

__all__ = [
    'BaseHandler',
    'CertificatesHandler'
]