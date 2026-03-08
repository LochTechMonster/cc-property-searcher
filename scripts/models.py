"""Property dataclass and related models for property email analyzer."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Address:
    """Parsed address components."""
    full: str
    street: Optional[str] = None
    suburb: Optional[str] = None
    postcode: Optional[str] = None
    state: Optional[str] = None


@dataclass
class Price:
    """Property price information."""
    display: str
    min: Optional[int] = None
    max: Optional[int] = None


@dataclass
class Attributes:
    """Core property attributes."""
    bedrooms: Optional[int] = None
    bathrooms: Optional[int] = None
    parking: Optional[int] = None
    property_type: Optional[str] = None
    internal_area_sqm: Optional[float] = None
    strata_quarterly: Optional[float] = None


@dataclass
class Agent:
    """Real estate agent information."""
    name: Optional[str] = None
    agency: Optional[str] = None
    phone: Optional[str] = None


@dataclass
class Inspection:
    """Scheduled inspection time."""
    date: str  # ISO date string
    start_time: Optional[str] = None  # e.g., "10:00"
    end_time: Optional[str] = None  # e.g., "10:30"
    display: Optional[str] = None  # Original display text


@dataclass
class Analysis:
    """Analysis results for a property."""
    score: Optional[int] = None
    analyzed_date: Optional[str] = None


@dataclass
class Property:
    """Core property entity representing a scraped property listing.

    Storage: output/<suburb>/<property-id>/metadata.json
    """
    id: str
    source: str  # "realestate" or "domain"
    url: str
    fetch_date: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    address: Address = field(default_factory=lambda: Address(full=""))
    price: Price = field(default_factory=lambda: Price(display=""))
    attributes: Attributes = field(default_factory=Attributes)
    features: list[str] = field(default_factory=list)
    description: str = ""
    agent: Agent = field(default_factory=Agent)
    images: list[str] = field(default_factory=list)
    inspections: list["Inspection"] = field(default_factory=list)
    analysis: Analysis = field(default_factory=Analysis)

    def to_dict(self) -> dict:
        """Convert property to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "source": self.source,
            "url": self.url,
            "fetch_date": self.fetch_date,
            "address": {
                "full": self.address.full,
                "street": self.address.street,
                "suburb": self.address.suburb,
                "postcode": self.address.postcode,
                "state": self.address.state,
            },
            "price": {
                "display": self.price.display,
                "min": self.price.min,
                "max": self.price.max,
            },
            "attributes": {
                "bedrooms": self.attributes.bedrooms,
                "bathrooms": self.attributes.bathrooms,
                "parking": self.attributes.parking,
                "property_type": self.attributes.property_type,
                "internal_area_sqm": self.attributes.internal_area_sqm,
                "strata_quarterly": self.attributes.strata_quarterly,
            },
            "features": self.features,
            "description": self.description,
            "agent": {
                "name": self.agent.name,
                "agency": self.agent.agency,
                "phone": self.agent.phone,
            },
            "images": self.images,
            "inspections": [
                {
                    "date": insp.date,
                    "start_time": insp.start_time,
                    "end_time": insp.end_time,
                    "display": insp.display,
                }
                for insp in self.inspections
            ],
            "analysis": {
                "score": self.analysis.score,
                "analyzed_date": self.analysis.analyzed_date,
            },
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Property":
        """Create Property from dictionary (e.g., loaded from JSON)."""
        address_data = data.get("address", {})
        price_data = data.get("price", {})
        attributes_data = data.get("attributes", {})
        agent_data = data.get("agent", {})
        analysis_data = data.get("analysis", {})

        return cls(
            id=data.get("id", ""),
            source=data.get("source", ""),
            url=data.get("url", ""),
            fetch_date=data.get("fetch_date", ""),
            address=Address(
                full=address_data.get("full", ""),
                street=address_data.get("street"),
                suburb=address_data.get("suburb"),
                postcode=address_data.get("postcode"),
                state=address_data.get("state"),
            ),
            price=Price(
                display=price_data.get("display", ""),
                min=price_data.get("min"),
                max=price_data.get("max"),
            ),
            attributes=Attributes(
                bedrooms=attributes_data.get("bedrooms"),
                bathrooms=attributes_data.get("bathrooms"),
                parking=attributes_data.get("parking"),
                property_type=attributes_data.get("property_type"),
                internal_area_sqm=attributes_data.get("internal_area_sqm"),
                strata_quarterly=attributes_data.get("strata_quarterly"),
            ),
            features=data.get("features", []),
            description=data.get("description", ""),
            agent=Agent(
                name=agent_data.get("name"),
                agency=agent_data.get("agency"),
                phone=agent_data.get("phone"),
            ),
            images=data.get("images", []),
            inspections=[
                Inspection(
                    date=insp.get("date", ""),
                    start_time=insp.get("start_time"),
                    end_time=insp.get("end_time"),
                    display=insp.get("display"),
                )
                for insp in data.get("inspections", [])
            ],
            analysis=Analysis(
                score=analysis_data.get("score"),
                analyzed_date=analysis_data.get("analyzed_date"),
            ),
        )
