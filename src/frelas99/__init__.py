"""99Freelas -> JSON: CLI, Monitor, and Local API for 99freelas.com.br projects."""

from .client import Freelas99Client
from .models import Project, ProjectDetail

__version__ = "0.1.0"
__all__ = ["Freelas99Client", "Project", "ProjectDetail"]