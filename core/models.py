from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import declarative_base, relationship


Base = declarative_base()


def _utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)
    role = Column(String(20), default="analyst")
    is_active = Column(Boolean, default=True)


class GeopoliticalEvent(Base):
    __tablename__ = "geopolitical_events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(300), nullable=False)
    description = Column(Text)
    event_type = Column(String(50))
    region = Column(String(100))
    country_iso = Column(String(10))
    country_name = Column(String(100))
    severity = Column(Integer, default=5)
    lat = Column(Float)
    lon = Column(Float)
    affected_sectors = Column(Text)
    price_impact_energy = Column(Float, default=0.0)
    price_impact_equity = Column(Float, default=0.0)
    price_impact_shipping = Column(Float, default=0.0)
    supply_chain_disruption = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    detected_at = Column(DateTime(timezone=True), default=_utc_now)
    impacts = relationship("SupplyChainImpact", back_populates="event")


class CountryRiskScore(Base):
    __tablename__ = "country_risk_scores"

    id = Column(Integer, primary_key=True)
    country_iso = Column(String(10), unique=True, index=True)
    country_name = Column(String(100))
    risk_score = Column(Float)
    risk_level = Column(String(20))
    trend = Column(String(10))
    lat = Column(Float)
    lon = Column(Float)
    updated_at = Column(DateTime(timezone=True), default=_utc_now)


class NewsArticle(Base):
    __tablename__ = "news_articles"

    id = Column(Integer, primary_key=True)
    source = Column(String(100), index=True)
    headline = Column(String(500))
    content = Column(Text)
    country_iso = Column(String(10))
    region = Column(String(100))
    event_type = Column(String(50))
    sentiment_score = Column(Float)
    geopolitical_risk_score = Column(Float)
    published_at = Column(DateTime(timezone=True), default=_utc_now)


class SupplyChainImpact(Base):
    __tablename__ = "supply_chain_impacts"

    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey("geopolitical_events.id"), nullable=True)
    route_name = Column(String(300))
    from_location = Column(String(200))
    from_lat = Column(Float)
    from_lon = Column(Float)
    to_location = Column(String(200))
    to_lat = Column(Float)
    to_lon = Column(Float)
    commodity = Column(String(100))
    disruption_pct = Column(Float, default=0.0)
    reroute_suggestion = Column(Text)
    extra_days_delay = Column(Integer, default=0)
    extra_cost_pct = Column(Float, default=0.0)
    event = relationship("GeopoliticalEvent", back_populates="impacts")
