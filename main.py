import json
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from pydantic_settings import BaseSettings
from sqlalchemy.orm import Session

from core.models import Base, CountryRiskScore, GeopoliticalEvent, NewsArticle, SupplyChainImpact, User
from database import SessionLocal, engine, get_db
from demo_seeded_data import build_dataset as build_demo_dataset
from event_scrapers import build_dataset as build_live_dataset


class Settings(BaseSettings):
    database_url: str = "sqlite:///./georisk.db"
    secret_key: str = "dev-only-change-me"
    algorithm: str = "HS256"
    access_token_expire_hours: int = 12
    data_mode: str = "seeded_demo"

    model_config = {"extra": "ignore", "env_file": ".env"}


settings = Settings()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token", auto_error=False)


def create_access_token(username: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(hours=settings.access_token_expire_hours)
    return jwt.encode({"sub": username, "exp": expire}, settings.secret_key, algorithm=settings.algorithm)


def optional_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    if not token:
        return None
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        username = payload.get("sub")
        return db.query(User).filter_by(username=username, is_active=True).first()
    except JWTError:
        return None


def require_user(user: User | None = Depends(optional_user)):
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    return user


class AnalyzeRequest(BaseModel):
    region: str
    event_type: str
    severity: int = 5


def _load_dataset() -> dict:
    if settings.data_mode == "live":
        return build_live_dataset()
    return build_demo_dataset()


def _seed(db: Session):
    if db.query(GeopoliticalEvent).count() > 0:
        return

    dataset = _load_dataset()

    for user_data in dataset.get("users", []):
        if not db.query(User).filter_by(username=user_data["username"]).first():
            db.add(
                User(
                    username=user_data["username"],
                    hashed_password=pwd_context.hash(user_data["password"]),
                    role=user_data.get("role", "analyst"),
                )
            )

    event_ids = {}
    for event_data in dataset.get("events", []):
        event_payload = event_data.copy()
        event_payload["affected_sectors"] = json.dumps(event_payload.get("affected_sectors", []))
        event = GeopoliticalEvent(**event_payload)
        db.add(event)
        db.flush()
        event_ids[event_data["country_iso"]] = event.id

    for risk in dataset.get("country_risks", []):
        db.add(CountryRiskScore(**risk))

    for article in dataset.get("news", []):
        db.add(NewsArticle(**article))

    for route in dataset.get("routes", []):
        route_payload = route.copy()
        route_payload["event_id"] = event_ids.get(route_payload.pop("event_country_iso", None))
        db.add(SupplyChainImpact(**route_payload))

    db.commit()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        _seed(db)
    finally:
        db.close()
    yield


app = FastAPI(title="DAO Geopolitical Risk Scrambler", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

API = "/api/v1"


@app.post(f"{API}/auth/token")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter_by(username=form.username).first()
    if not user or not pwd_context.verify(form.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect credentials")
    return {"access_token": create_access_token(user.username), "token_type": "bearer"}


@app.get("/health")
def health():
    return {"status": "healthy", "service": "dao-geopolitical-risk-scrambler", "version": "1.0.0", "data_mode": settings.data_mode}


@app.get(f"{API}/events")
def list_events(active_only: bool = False, db: Session = Depends(get_db)):
    query = db.query(GeopoliticalEvent)
    if active_only:
        query = query.filter_by(is_active=True)
    events = query.order_by(GeopoliticalEvent.severity.desc()).all()
    return {"value": [{"id": event.id, "title": event.title, "description": event.description, "event_type": event.event_type, "region": event.region, "country_iso": event.country_iso, "country_name": event.country_name, "severity": event.severity, "lat": event.lat, "lon": event.lon, "affected_sectors": json.loads(event.affected_sectors or "[]"), "price_impact_energy": event.price_impact_energy, "price_impact_equity": event.price_impact_equity, "price_impact_shipping": event.price_impact_shipping, "supply_chain_disruption": event.supply_chain_disruption, "is_active": event.is_active, "detected_at": event.detected_at.isoformat() if event.detected_at else None} for event in events], "Count": len(events)}


@app.get(f"{API}/events/active")
def active_events(db: Session = Depends(get_db)):
    return list_events(active_only=True, db=db)


@app.get(f"{API}/events/{{event_id}}")
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.get(GeopoliticalEvent, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return {"id": event.id, "title": event.title, "description": event.description, "event_type": event.event_type, "region": event.region, "country_iso": event.country_iso, "country_name": event.country_name, "severity": event.severity, "lat": event.lat, "lon": event.lon, "affected_sectors": json.loads(event.affected_sectors or "[]"), "price_impact_energy": event.price_impact_energy, "price_impact_equity": event.price_impact_equity, "price_impact_shipping": event.price_impact_shipping, "supply_chain_disruption": event.supply_chain_disruption, "is_active": event.is_active, "detected_at": event.detected_at.isoformat() if event.detected_at else None, "impacts": [{"route_name": impact.route_name, "commodity": impact.commodity, "disruption_pct": impact.disruption_pct, "reroute_suggestion": impact.reroute_suggestion} for impact in event.impacts]}


@app.get(f"{API}/risk/countries")
def country_risks(db: Session = Depends(get_db)):
    rows = db.query(CountryRiskScore).order_by(CountryRiskScore.risk_score.desc()).all()
    return {"value": [{"country_iso": row.country_iso, "country_name": row.country_name, "risk_score": row.risk_score, "risk_level": row.risk_level, "trend": row.trend, "lat": row.lat, "lon": row.lon, "updated_at": row.updated_at.isoformat() if row.updated_at else None} for row in rows], "Count": len(rows)}


@app.get(f"{API}/risk/summary")
def risk_summary(db: Session = Depends(get_db)):
    events = db.query(GeopoliticalEvent).filter_by(is_active=True).all()
    countries = db.query(CountryRiskScore).all()
    critical = [country for country in countries if country.risk_level == "critical"]
    high = [country for country in countries if country.risk_level == "high"]
    avg_disruption = sum(event.supply_chain_disruption for event in events) / max(len(events), 1)
    positive_energy_impacts = [event.price_impact_energy for event in events if event.price_impact_energy > 0]
    avg_energy_impact = sum(positive_energy_impacts) / max(len(positive_energy_impacts), 1)
    highest_event = max(events, key=lambda event: event.severity).title if events else "None"
    return {"active_events": len(events), "critical_countries": len(critical), "high_risk_countries": len(high), "avg_supply_chain_disruption_pct": round(avg_disruption, 1), "avg_energy_price_impact_pct": round(avg_energy_impact, 1), "global_risk_index": round((len(critical) * 25 + len(high) * 10 + avg_disruption * 0.5) / 10, 1), "highest_severity_event": highest_event}


@app.get(f"{API}/news")
def list_news(limit: int = 20, db: Session = Depends(get_db)):
    articles = db.query(NewsArticle).order_by(NewsArticle.published_at.desc()).limit(limit).all()
    return {"value": [{"id": article.id, "source": article.source, "headline": article.headline, "country_iso": article.country_iso, "region": article.region, "event_type": article.event_type, "sentiment_score": article.sentiment_score, "geopolitical_risk_score": article.geopolitical_risk_score, "published_at": article.published_at.isoformat() if article.published_at else None} for article in articles], "Count": len(articles)}


@app.get(f"{API}/supply-chain/routes")
def supply_chain_routes(db: Session = Depends(get_db)):
    impacts = db.query(SupplyChainImpact).order_by(SupplyChainImpact.disruption_pct.desc()).all()
    return {"value": [{"id": impact.id, "route_name": impact.route_name, "from_location": impact.from_location, "from_lat": impact.from_lat, "from_lon": impact.from_lon, "to_location": impact.to_location, "to_lat": impact.to_lat, "to_lon": impact.to_lon, "commodity": impact.commodity, "disruption_pct": impact.disruption_pct, "reroute_suggestion": impact.reroute_suggestion, "extra_days_delay": impact.extra_days_delay, "extra_cost_pct": impact.extra_cost_pct, "event_id": impact.event_id} for impact in impacts], "Count": len(impacts)}


@app.post(f"{API}/risk/analyze")
def analyze_risk(request: AnalyzeRequest):
    weights = {
        "armed_conflict": {"energy": 2.8, "equity": -1.2, "shipping": 2.1, "sc_disruption": 3.0},
        "sanctions": {"energy": 1.5, "equity": -0.9, "shipping": 1.2, "sc_disruption": 2.0},
        "regulation": {"energy": 0.2, "equity": -0.4, "shipping": 0.1, "sc_disruption": 0.5},
        "market_shock": {"energy": 0.8, "equity": -1.8, "shipping": 0.6, "sc_disruption": 1.2},
        "shipping_disruption": {"energy": 0.6, "equity": -0.5, "shipping": 3.5, "sc_disruption": 2.8},
        "geopolitical_tension": {"energy": 0.9, "equity": -0.8, "shipping": 0.7, "sc_disruption": 1.0},
    }
    weight = weights.get(request.event_type, {"energy": 1.0, "equity": -0.5, "shipping": 0.5, "sc_disruption": 1.0})
    severity = request.severity
    return {
        "region": request.region,
        "event_type": request.event_type,
        "severity": severity,
        "simulated_energy_price_impact_pct": round(weight["energy"] * severity, 1),
        "simulated_equity_impact_pct": round(weight["equity"] * severity, 1),
        "simulated_shipping_cost_impact_pct": round(weight["shipping"] * severity, 1),
        "simulated_supply_chain_disruption_pct": round(min(weight["sc_disruption"] * severity * 2, 100), 1),
        "confidence": round(0.55 + (severity / 30), 2),
        "recommendation": "Immediate rerouting recommended" if weight["sc_disruption"] * severity > 20 else ("Monitor closely" if weight["sc_disruption"] * severity > 10 else "Low impact expected"),
    }
