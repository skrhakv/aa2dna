    # Lifting classes to the package level
from .engine import MappingEngine
from .models import CoordinateMapping, CoordinateMappingList, GenomicLocation, ProteinLocation

# This controls what 'from src.mapper import *' would import
__all__ = ["MappingEngine", "CoordinateMapping", "GenomicLocation", "ProteinLocation", "CoordinateMappingList"]