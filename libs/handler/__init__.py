"""
Módulo de handlers para la API.
Contiene todos los controladores para los diferentes recursos.
"""

from .base_handler import BaseHandler
from .certificates_handler import CertificatesHandler
from .institutions_handler import InstitutionsHandler

__all__ = [
    'BaseHandler',
    'CertificatesHandler',
    'InstitutionsHandler'
]