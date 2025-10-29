"""
Módulo de handlers para la API.
Contiene todos los controladores para los diferentes recursos.
"""

from .base_handler import BaseHandler
from .certificates_handler import CertificatesHandler
from .institutions_handler import InstitutionsHandler
from .students_handler import StudentsHandler
from .permittee_handler import PermitteeHandler

__all__ = [
    'BaseHandler',
    'CertificatesHandler',
    'InstitutionsHandler',
    'StudentsHandler',
    'PermitteeHandler',
]