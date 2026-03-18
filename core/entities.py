"""
Core business entities for cemetery management.

These classes represent the domain objects and contain no UI or database logic.
They are pure Python data classes with type hints.
"""

from dataclasses import dataclass
from typing import Optional, List


@dataclass
class Cemetery:
    """Represents a cemetery entity."""
    id: Optional[int] = None
    name: str = ""
    location: str = ""
    address: str = ""
    notes: str = ""


@dataclass
class Section:
    """Represents a section within a cemetery."""
    id: Optional[int] = None
    cemetery_id: int = 0
    name: str = ""
    notes: str = ""


@dataclass
class Block:
    """Represents a block within a section."""
    id: Optional[int] = None
    section_id: int = 0
    name: str = ""
    notes: str = ""


@dataclass
class Lot:
    """Represents a lot within a block."""
    id: Optional[int] = None
    block_id: int = 0
    lot_number: str = ""
    owner_id: Optional[int] = None
    notes: str = ""


@dataclass
class Gravesite:
    """Represents a specific burial spot within a lot."""
    id: Optional[int] = None
    lot_id: int = 0
    gravesite_number: str = ""
    status: str = "Available"  # Available, Sold, Occupied
    notes: str = ""


@dataclass
class Owner:
    """Represents a plot owner/purchaser."""
    id: Optional[int] = None
    first_name: str = ""
    last_name: str = ""
    address: str = ""
    phone: str = ""
    email: str = ""
    purchase_date: Optional[str] = None
    notes: str = ""


@dataclass
class Burial:
    """Represents a burial record."""
    id: Optional[int] = None
    gravesite_id: int = 0
    first_name: str = ""
    last_name: str = ""
    date_buried: Optional[str] = None
    date_of_death: Optional[str] = None
    notes: str = ""


class EntityType:
    """Constants for entity type names."""
    CEMETERIES = "Cemeteries"
    SECTIONS = "Sections"
    BLOCKS = "Blocks"
    LOTS = "Lots"
    GRAVESITES = "Gravesites"
    OWNERS = "Owners"
    BURIALS = "Burials"

    ALL = [CEMETERIES, SECTIONS, BLOCKS, LOTS, GRAVESITES, OWNERS, BURIALS]


class GravesiteStatus:
    """Constants for gravesite status values."""
    AVAILABLE = "Available"
    SOLD = "Sold"
    OCCUPIED = "Occupied"

    ALL = [AVAILABLE, SOLD, OCCUPIED]


# Layer name to entity class mapping
LAYER_ENTITY_MAP = {
    EntityType.CEMETERIES: Cemetery,
    EntityType.SECTIONS: Section,
    EntityType.BLOCKS: Block,
    EntityType.LOTS: Lot,
    EntityType.GRAVESITES: Gravesite,
    EntityType.OWNERS: Owner,
    EntityType.BURIALS: Burial,
}