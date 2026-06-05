"""SQLAlchemy ORM models.

Importing every model here ensures they are registered on ``Base.metadata``
so Alembic's ``--autogenerate`` can detect every table.
"""

from app.models.activity_log import ActivityLog
from app.models.advisory import Advisory
from app.models.collective_sale import CollectiveSale, CollectiveSaleCommit
from app.models.crop_cycle import CropCycle
from app.models.daily_rainfall import DailyRainfall
from app.models.digital_twin_simulation import DigitalTwinSimulation
from app.models.equipment import Equipment, EquipmentRental
from app.models.farmer import Farmer
from app.models.farmer_device import FarmerDevice
from app.models.farmer_scheme_application import FarmerSchemeApplication
from app.models.group_purchase import GroupPurchase, GroupPurchaseJoin
from app.models.insurance_claim import InsuranceClaim
from app.models.irrigation_event import IrrigationEvent
from app.models.land_parcel import LandParcel
from app.models.mandi_price import MandiPrice
from app.models.ndvi_snapshot import NdviSnapshot
from app.models.pest_report import PestReport
from app.models.scheme import Scheme
from app.models.tutorial_progress import TutorialProgress
from app.models.yield_record import YieldRecord

__all__ = [
    "ActivityLog",
    "Advisory",
    "CollectiveSale",
    "CollectiveSaleCommit",
    "CropCycle",
    "DailyRainfall",
    "DigitalTwinSimulation",
    "Equipment",
    "EquipmentRental",
    "Farmer",
    "FarmerDevice",
    "FarmerSchemeApplication",
    "GroupPurchase",
    "GroupPurchaseJoin",
    "InsuranceClaim",
    "IrrigationEvent",
    "LandParcel",
    "MandiPrice",
    "NdviSnapshot",
    "PestReport",
    "Scheme",
    "TutorialProgress",
    "YieldRecord",
]
