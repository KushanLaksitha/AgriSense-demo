"""
AgriSense - User Profile Service
Implements:
  FR11 Retrieve User Profile Data
Process:
  Query database for user profile including contact details, district/region, crop preferences, notification settings.
"""

import logging
from sqlalchemy.exc import SQLAlchemyError

from database.db_manager import get_session
from database.models import User, UserProfile, Region
from services.session_service import validate_session

logger = logging.getLogger("agrisense.profile")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("[%(asctime)s] %(levelname)s - %(name)s: %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
logger.setLevel(logging.INFO)


class ProfileError(Exception):
    pass


def retrieve_user_profile(user_id: int, requesting_user_id: int = None, session_token: str = None) -> dict:
    """
    FR11: Retrieve User Profile Data.
    Fetches current profile information for the logged-in user.

    Business Rules:
      1. Only authenticated users can access profile.
      2. Users can only view their own profile.
      3. Profile must include all editable fields (contact details, district/region, crop preferences, notification settings).

    :param user_id: ID of the user whose profile is to be retrieved
    :param requesting_user_id: ID of the user making the request (for ownership check)
    :param session_token: Session token for authentication check (optional)
    :return: dict containing full user profile data object
    :raises ProfileError: If authentication fails, unauthorized access is attempted, or user not found.
    """
    if not user_id:
        raise ProfileError("User ID is required to retrieve profile data.")

    # 1. Authenticated session check (if session_token provided)
    if session_token:
        is_valid, session_data, msg = validate_session(session_token)
        if not is_valid or not session_data:
            raise ProfileError(f"Authentication required: {msg}")
        if session_data["user_id"] != user_id:
            raise ProfileError("Unauthorized access: Users can only view their own profile.")

    # 2. Ownership check (if requesting_user_id provided)
    if requesting_user_id is not None and requesting_user_id != user_id:
        raise ProfileError("Unauthorized access: Users can only view their own profile.")

    session = get_session()
    try:
        user = session.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise ProfileError(f"User profile for user ID {user_id} not found.")

        # Extract profile & region details
        contact_number = ""
        preferred_crops = ""
        notification_settings = "all"
        region_name = ""
        district = ""

        if user.profile:
            contact_number = user.profile.contact_number or ""
            preferred_crops = user.profile.preferred_crops or ""
            notification_settings = user.profile.notification_settings or "all"
            if user.profile.region:
                region_name = user.profile.region.region_name or ""
                district = user.profile.region.district or ""

        profile_data = {
            "user_id": user.user_id,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "user_type": user.user_type,
            "status": user.status,
            "contact_number": contact_number,
            "district": district,
            "region_name": region_name,
            "preferred_crops": preferred_crops,
            "notification_settings": notification_settings,
            "created_at": user.created_at,
            "activated_at": user.activated_at,
        }

        logger.info(f"Retrieved profile data for user_id={user_id} ({user.email})")
        return profile_data

    except SQLAlchemyError as e:
        session.rollback()
        logger.error(f"Database error retrieving profile for user_id={user_id}: {e}")
        raise ProfileError("Database error occurred while retrieving user profile data.") from e
    finally:
        session.close()
