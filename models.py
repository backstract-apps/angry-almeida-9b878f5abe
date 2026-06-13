from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AnalyticsChannelStats(Base):
    __tablename__ = "analytics_channel_stats"

    id = Column(Integer, primary_key=True, autoincrement=True)
    channel_id = Column(Integer)
    community_id = Column(Integer)
    snapshot_date = Column(String)
    messages_count = Column(Integer)
    active_users_count = Column(Integer)
    peak_hour = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AnalyticsDailySnapshots(Base):
    __tablename__ = "analytics_daily_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    community_id = Column(Integer)
    snapshot_date = Column(String)
    total_members = Column(Integer)
    active_users_count = Column(Integer)
    new_members_count = Column(Integer)
    total_messages_count = Column(Integer)
    moderation_actions_count = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ChannelNotificationPrefs(Base):
    __tablename__ = "channel_notification_prefs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    channel_id = Column(Integer)
    is_muted = Column(Integer)
    notify_mentions_only = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Channels(Base):
    __tablename__ = "channels"

    id = Column(Integer, primary_key=True, autoincrement=True)
    community_id = Column(Integer)
    name = Column(String)
    description = Column(String, nullable=True)
    is_default = Column(Integer)
    is_archived = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Communities(Base):
    __tablename__ = "communities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    invite_code = Column(String)
    logo_url = Column(String, nullable=True)
    created_by = Column(Integer)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Memberships(Base):
    __tablename__ = "memberships"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    community_id = Column(Integer)
    member_role = Column(String)
    status = Column(String)
    joined_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MessageReactions(Base):
    __tablename__ = "message_reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    message_id = Column(Integer)
    user_id = Column(Integer)
    emoji = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Messages(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    channel_id = Column(Integer)
    community_id = Column(Integer)
    author_id = Column(Integer)
    content = Column(String)
    attachment_url = Column(String, nullable=True)
    is_pinned = Column(Integer)
    is_deleted = Column(Integer)
    pinned_by = Column(Integer, nullable=True)
    pinned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    edited_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ModerationLogs(Base):
    __tablename__ = "moderation_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    community_id = Column(Integer)
    admin_id = Column(Integer)
    target_user_id = Column(Integer, nullable=True)
    target_message_id = Column(Integer, nullable=True)
    action = Column(String)
    reason = Column(String, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    community_id = Column(Integer, nullable=True)
    type = Column(String)
    reference_id = Column(Integer, nullable=True)
    reference_type = Column(String, nullable=True)
    body = Column(String, nullable=True)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String)
    avatar_url = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    last_active_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    dark_mode = Column(Integer)
    language = Column(String)
    notify_mentions = Column(Integer)
    notify_pins = Column(Integer)
    notify_admin_actions = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


