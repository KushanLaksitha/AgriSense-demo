"""
AgriSense - Database Models
Mirrors the EER Diagram (SDS Section 4.2):
User -- UserProfile -- Region
User -- Recommendation / Alert / Feedback
Crop -- ProductionRecord -- MarketPrice -- Prediction -- Recommendation/Alert
"""

from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


def utcnow():
    return datetime.now(timezone.utc)


class Region(Base):
    __tablename__ = "regions"

    region_id = Column(Integer, primary_key=True, autoincrement=True)
    region_name = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)

    profiles = relationship("UserProfile", back_populates="region")


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)  # bcrypt hash - NFR12
    user_type = Column(String(20), nullable=False)  # Farmer / Trader / Policymaker
    status = Column(String(20), default="inactive")  # inactive/active - FR3/FR5
    created_at = Column(DateTime, default=utcnow)
    activated_at = Column(DateTime, nullable=True)  # FR5: activation timestamp
    failed_login_attempts = Column(Integer, default=0, nullable=False)  # FR6: lockout tracker
    lockout_until = Column(DateTime, nullable=True)  # FR6: lockout expiration timestamp

    profile = relationship("UserProfile", back_populates="user", uselist=False)
    recommendations = relationship("Recommendation", back_populates="user")
    alerts = relationship("Alert", back_populates="user")
    feedbacks = relationship("Feedback", back_populates="user")
    tokens = relationship("VerificationToken", back_populates="user", cascade="all, delete-orphan")
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")


class VerificationToken(Base):
    __tablename__ = "verification_tokens"

    token_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    token = Column(String(255), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    is_used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow)
    used_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="tokens")


class UserSession(Base):
    __tablename__ = "user_sessions"

    session_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    session_token = Column(String(255), unique=True, nullable=False, index=True)
    user_role = Column(String(50), nullable=False)
    ip_address = Column(String(45), nullable=True, default="127.0.0.1")
    login_time = Column(DateTime, default=utcnow, nullable=False)
    last_activity = Column(DateTime, default=utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    user = relationship("User", back_populates="sessions")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    profile_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, unique=True)
    region_id = Column(Integer, ForeignKey("regions.region_id"), nullable=True)
    contact_number = Column(String(20))
    preferred_crops = Column(String(255))  # comma-separated crop names
    notification_settings = Column(String(255), default="all")

    user = relationship("User", back_populates="profile")
    region = relationship("Region", back_populates="profiles")


class Crop(Base):
    __tablename__ = "crops"

    crop_id = Column(Integer, primary_key=True, autoincrement=True)
    crop_name = Column(String(100), nullable=False, unique=True)
    category = Column(String(100))

    production_records = relationship("ProductionRecord", back_populates="crop")
    market_prices = relationship("MarketPrice", back_populates="crop")
    predictions = relationship("Prediction", back_populates="crop")


class ProductionRecord(Base):
    __tablename__ = "production_records"

    production_id = Column(Integer, primary_key=True, autoincrement=True)
    crop_id = Column(Integer, ForeignKey("crops.crop_id"), nullable=False)
    region_id = Column(Integer, ForeignKey("regions.region_id"), nullable=True)
    season = Column(String(50))
    quantity = Column(Float, nullable=False)
    record_date = Column(DateTime, default=utcnow)

    crop = relationship("Crop", back_populates="production_records")


class MarketPrice(Base):
    __tablename__ = "market_prices"

    price_id = Column(Integer, primary_key=True, autoincrement=True)
    crop_id = Column(Integer, ForeignKey("crops.crop_id"), nullable=False)
    region_id = Column(Integer, ForeignKey("regions.region_id"), nullable=True)
    price = Column(Float, nullable=False)
    date = Column(DateTime, default=utcnow)

    crop = relationship("Crop", back_populates="market_prices")


class Prediction(Base):
    __tablename__ = "predictions"

    prediction_id = Column(Integer, primary_key=True, autoincrement=True)
    crop_id = Column(Integer, ForeignKey("crops.crop_id"), nullable=False)
    prediction_type = Column(String(20))  # "price" / "production"
    predicted_value = Column(Float, nullable=False)
    predicted_date = Column(DateTime, nullable=False)
    forecast_period = Column(String(20))  # Weekly/Monthly/Seasonal
    model_version = Column(String(50))
    confidence_level = Column(Float, nullable=True)
    created_at = Column(DateTime, default=utcnow)

    crop = relationship("Crop", back_populates="predictions")
    recommendations = relationship("Recommendation", back_populates="prediction")
    alerts = relationship("Alert", back_populates="prediction")


class Recommendation(Base):
    __tablename__ = "recommendations"

    recommendation_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    prediction_id = Column(Integer, ForeignKey("predictions.prediction_id"), nullable=True)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow)

    user = relationship("User", back_populates="recommendations")
    prediction = relationship("Prediction", back_populates="recommendations")


class Alert(Base):
    __tablename__ = "alerts"

    alert_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    prediction_id = Column(Integer, ForeignKey("predictions.prediction_id"), nullable=True)
    alert_type = Column(String(50))  # price_drop / shortage / oversupply / climate
    message = Column(Text, nullable=False)
    severity = Column(String(20), default="Low")  # Low/Medium/High/Critical
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utcnow)

    user = relationship("User", back_populates="alerts")
    prediction = relationship("Prediction", back_populates="alerts")


class Feedback(Base):
    __tablename__ = "feedback"

    feedback_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(50), nullable=True)
    rating = Column(Integer, nullable=True)  # 1-5
    status = Column(String(20), default="pending review")
    created_at = Column(DateTime, default=utcnow)

    user = relationship("User", back_populates="feedbacks")
