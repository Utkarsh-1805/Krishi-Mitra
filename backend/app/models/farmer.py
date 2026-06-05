"""Farmer model — the central entity of Krishi Mitra.

Every person using the app has exactly one farmer profile. The phone
number is the login identifier. Aadhaar is never stored raw — only a
SHA-256 hash, so we can match a farmer without holding sensitive data.
"""

from datetime import datetime
from typing import Any

from geoalchemy2 import Geography
from sqlalchemy import Boolean, DateTime, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base
from app.models.base import TimestampMixin, UUIDMixin


class Farmer(Base, UUIDMixin, TimestampMixin):
    """A registered farmer and their profile details."""

    __tablename__ = "farmers"

    # Login + identity.
    phone: Mapped[str] = mapped_column(String(15), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    aadhaar_hash: Mapped[str | None] = mapped_column(String(64))

    # Location — district/block are used for spatial alerts and grouping.
    district: Mapped[str] = mapped_column(String(100), nullable=False)
    block: Mapped[str] = mapped_column(String(100), nullable=False)
    village: Mapped[str | None] = mapped_column(String(255))
    # PostGIS point (lat/lng). spatial_index=True -> GiST index "idx_farmers_location".
    location: Mapped[Any | None] = mapped_column(
        Geography(geometry_type="POINT", srid=4326)
    )

    # Personalisation — language and how tech-comfortable the farmer is.
    preferred_lang: Mapped[str] = mapped_column(
        String(20), server_default="hi", nullable=False
    )
    digital_literacy_level: Mapped[str] = mapped_column(
        String(20), server_default="basic", nullable=False
    )
    profile_complete: Mapped[bool] = mapped_column(
        Boolean, server_default=text("false"), nullable=False
    )

    # How the alert engine should reach this farmer:
    #   'auto'          — priority-based fan-out (default; matches old behavior)
    #   'sms_only'      — feature-phone farmer who never installed the app
    #   'whatsapp_first' — opt-in via WhatsApp; SMS only on fallback
    #   'push_only'     — power user who silenced SMS/WhatsApp
    preferred_channel: Mapped[str] = mapped_column(
        String(20), server_default="auto", nullable=False
    )

    # KVK officers / admins log into the dashboard with the same phone+OTP
    # flow as farmers; this flag is the only thing that distinguishes them.
    is_admin: Mapped[bool] = mapped_column(
        Boolean, server_default=text("false"), nullable=False
    )

    # Soft delete — farmers are never hard-deleted (other tables are).
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
