from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_channels(
    request: Request,
    db: Session,
):

    query = db.query(models.Channels)

    channels_all = query.all()
    channels_all = (
        [new_data.to_dict() for new_data in channels_all]
        if channels_all
        else channels_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channels_all": channels_all},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_user_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.UserSettings)

    user_settings_all = query.all()
    user_settings_all = (
        [new_data.to_dict() for new_data in user_settings_all]
        if user_settings_all
        else user_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_all": user_settings_all},
    }
    return res


async def get_channel_notification_prefs(
    request: Request,
    db: Session,
):

    query = db.query(models.ChannelNotificationPrefs)

    channel_notification_prefs_all = query.all()
    channel_notification_prefs_all = (
        [new_data.to_dict() for new_data in channel_notification_prefs_all]
        if channel_notification_prefs_all
        else channel_notification_prefs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channel_notification_prefs_all": channel_notification_prefs_all},
    }
    return res


async def get_channel_notification_prefs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChannelNotificationPrefs)
    query = query.filter(and_(models.ChannelNotificationPrefs.id == id))

    channel_notification_prefs_one = query.first()

    channel_notification_prefs_one = (
        (
            channel_notification_prefs_one.to_dict()
            if hasattr(channel_notification_prefs_one, "to_dict")
            else vars(channel_notification_prefs_one)
        )
        if channel_notification_prefs_one
        else channel_notification_prefs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channel_notification_prefs_one": channel_notification_prefs_one},
    }
    return res


async def post_channel_notification_prefs(
    request: Request,
    db: Session,
    raw_data: schemas.PostChannelNotificationPrefs,
):
    user_id: Union[int, float] = raw_data.user_id
    channel_id: Union[int, float] = raw_data.channel_id
    is_muted: Union[int, float] = raw_data.is_muted
    notify_mentions_only: Union[int, float] = raw_data.notify_mentions_only
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_muted": is_muted,
        "channel_id": channel_id,
        "updated_at_dt": updated_at_dt,
        "notify_mentions_only": notify_mentions_only,
    }
    new_channel_notification_prefs = models.ChannelNotificationPrefs(
        **record_to_be_added
    )
    db.add(new_channel_notification_prefs)
    db.commit()
    db.refresh(new_channel_notification_prefs)
    channel_notification_prefs_inserted_record = (
        new_channel_notification_prefs.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "channel_notification_prefs_inserted_record": channel_notification_prefs_inserted_record
        },
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_analytics_daily_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.AnalyticsDailySnapshots)

    analytics_daily_snapshots_all = query.all()
    analytics_daily_snapshots_all = (
        [new_data.to_dict() for new_data in analytics_daily_snapshots_all]
        if analytics_daily_snapshots_all
        else analytics_daily_snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_daily_snapshots_all": analytics_daily_snapshots_all},
    }
    return res


async def get_analytics_channel_stats(
    request: Request,
    db: Session,
):

    query = db.query(models.AnalyticsChannelStats)

    analytics_channel_stats_all = query.all()
    analytics_channel_stats_all = (
        [new_data.to_dict() for new_data in analytics_channel_stats_all]
        if analytics_channel_stats_all
        else analytics_channel_stats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_channel_stats_all": analytics_channel_stats_all},
    }
    return res


async def get_analytics_channel_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AnalyticsChannelStats)
    query = query.filter(and_(models.AnalyticsChannelStats.id == id))

    analytics_channel_stats_one = query.first()

    analytics_channel_stats_one = (
        (
            analytics_channel_stats_one.to_dict()
            if hasattr(analytics_channel_stats_one, "to_dict")
            else vars(analytics_channel_stats_one)
        )
        if analytics_channel_stats_one
        else analytics_channel_stats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_channel_stats_one": analytics_channel_stats_one},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """KSNsQLFAPuC_4xJm3IzEA8fvDVr-so5H2rtvVU4Pyig="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_communities(
    request: Request,
    db: Session,
):

    query = db.query(models.Communities)

    communities_all = query.all()
    communities_all = (
        [new_data.to_dict() for new_data in communities_all]
        if communities_all
        else communities_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"communities_all": communities_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def get_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def put_channel_notification_prefs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChannelNotificationPrefsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    channel_id: Union[int, float] = raw_data.channel_id
    is_muted: Union[int, float] = raw_data.is_muted
    notify_mentions_only: Union[int, float] = raw_data.notify_mentions_only
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ChannelNotificationPrefs)
    query = query.filter(and_(models.ChannelNotificationPrefs.id == id))
    channel_notification_prefs_edited_record = query.first()

    if channel_notification_prefs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_muted": is_muted,
            "channel_id": channel_id,
            "updated_at_dt": updated_at_dt,
            "notify_mentions_only": notify_mentions_only,
        }.items():
            setattr(channel_notification_prefs_edited_record, key, value)

        db.commit()

        db.refresh(channel_notification_prefs_edited_record)

        channel_notification_prefs_edited_record = (
            channel_notification_prefs_edited_record.to_dict()
            if hasattr(channel_notification_prefs_edited_record, "to_dict")
            else vars(channel_notification_prefs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "channel_notification_prefs_edited_record": channel_notification_prefs_edited_record
        },
    }
    return res


async def delete_channel_notification_prefs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChannelNotificationPrefs)
    query = query.filter(and_(models.ChannelNotificationPrefs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        channel_notification_prefs_deleted = record_to_delete.to_dict()
    else:
        channel_notification_prefs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "channel_notification_prefs_deleted": channel_notification_prefs_deleted
        },
    }
    return res


async def get_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    user_settings_one = query.first()

    user_settings_one = (
        (
            user_settings_one.to_dict()
            if hasattr(user_settings_one, "to_dict")
            else vars(user_settings_one)
        )
        if user_settings_one
        else user_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_one": user_settings_one},
    }
    return res


async def post_user_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    dark_mode: Union[int, float] = raw_data.dark_mode
    language: str = raw_data.language
    notify_mentions: Union[int, float] = raw_data.notify_mentions
    notify_pins: Union[int, float] = raw_data.notify_pins
    notify_admin_actions: Union[int, float] = raw_data.notify_admin_actions
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "language": language,
        "dark_mode": dark_mode,
        "notify_pins": notify_pins,
        "updated_at_dt": updated_at_dt,
        "notify_mentions": notify_mentions,
        "notify_admin_actions": notify_admin_actions,
    }
    new_user_settings = models.UserSettings(**record_to_be_added)
    db.add(new_user_settings)
    db.commit()
    db.refresh(new_user_settings)
    user_settings_inserted_record = new_user_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_inserted_record": user_settings_inserted_record},
    }
    return res


async def put_user_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    dark_mode: Union[int, float] = raw_data.dark_mode
    language: str = raw_data.language
    notify_mentions: Union[int, float] = raw_data.notify_mentions
    notify_pins: Union[int, float] = raw_data.notify_pins
    notify_admin_actions: Union[int, float] = raw_data.notify_admin_actions
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))
    user_settings_edited_record = query.first()

    if user_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "language": language,
            "dark_mode": dark_mode,
            "notify_pins": notify_pins,
            "updated_at_dt": updated_at_dt,
            "notify_mentions": notify_mentions,
            "notify_admin_actions": notify_admin_actions,
        }.items():
            setattr(user_settings_edited_record, key, value)

        db.commit()

        db.refresh(user_settings_edited_record)

        user_settings_edited_record = (
            user_settings_edited_record.to_dict()
            if hasattr(user_settings_edited_record, "to_dict")
            else vars(user_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_edited_record": user_settings_edited_record},
    }
    return res


async def delete_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_settings_deleted = record_to_delete.to_dict()
    else:
        user_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_deleted": user_settings_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """KSNsQLFAPuC_4xJm3IzEA8fvDVr-so5H2rtvVU4Pyig="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_analytics_channel_stats(
    request: Request,
    db: Session,
    raw_data: schemas.PostAnalyticsChannelStats,
):
    channel_id: Union[int, float] = raw_data.channel_id
    community_id: Union[int, float] = raw_data.community_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    messages_count: Union[int, float] = raw_data.messages_count
    active_users_count: Union[int, float] = raw_data.active_users_count
    peak_hour: Union[int, float] = raw_data.peak_hour
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "peak_hour": peak_hour,
        "channel_id": channel_id,
        "community_id": community_id,
        "created_at_dt": created_at_dt,
        "snapshot_date": snapshot_date,
        "messages_count": messages_count,
        "active_users_count": active_users_count,
    }
    new_analytics_channel_stats = models.AnalyticsChannelStats(**record_to_be_added)
    db.add(new_analytics_channel_stats)
    db.commit()
    db.refresh(new_analytics_channel_stats)
    analytics_channel_stats_inserted_record = new_analytics_channel_stats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "analytics_channel_stats_inserted_record": analytics_channel_stats_inserted_record
        },
    }
    return res


async def put_analytics_channel_stats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAnalyticsChannelStatsId,
):
    id: str = raw_data.id
    channel_id: Union[int, float] = raw_data.channel_id
    community_id: Union[int, float] = raw_data.community_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    messages_count: Union[int, float] = raw_data.messages_count
    active_users_count: Union[int, float] = raw_data.active_users_count
    peak_hour: Union[int, float] = raw_data.peak_hour
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AnalyticsChannelStats)
    query = query.filter(and_(models.AnalyticsChannelStats.id == id))
    analytics_channel_stats_edited_record = query.first()

    if analytics_channel_stats_edited_record:
        for key, value in {
            "id": id,
            "peak_hour": peak_hour,
            "channel_id": channel_id,
            "community_id": community_id,
            "created_at_dt": created_at_dt,
            "snapshot_date": snapshot_date,
            "messages_count": messages_count,
            "active_users_count": active_users_count,
        }.items():
            setattr(analytics_channel_stats_edited_record, key, value)

        db.commit()

        db.refresh(analytics_channel_stats_edited_record)

        analytics_channel_stats_edited_record = (
            analytics_channel_stats_edited_record.to_dict()
            if hasattr(analytics_channel_stats_edited_record, "to_dict")
            else vars(analytics_channel_stats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "analytics_channel_stats_edited_record": analytics_channel_stats_edited_record
        },
    }
    return res


async def delete_analytics_channel_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AnalyticsChannelStats)
    query = query.filter(and_(models.AnalyticsChannelStats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        analytics_channel_stats_deleted = record_to_delete.to_dict()
    else:
        analytics_channel_stats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_channel_stats_deleted": analytics_channel_stats_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrYWthcmxhbWFuaXNoNDZAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiYjg3MmY1ZDgzZDU4NGY0MTg1NGE4NWM2MTYzNWIxNWEiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiTWFuaXNoS2FrYXJsYSIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTk3Njc4NSwgImV4cGlyeV90aW1lIjogMTc4MTk3Njc4NX2_cIWBcNGJ6lISNeZOFzbrqM7MNY4VrXjzV-6cqjRXbY8DUlDyL92gN0q3Q_ynesXZ5nRP2Q0i5jMGhZz9Tr8A",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_2a80c548a3f148cebf20e0d348385b13",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def get_memberships(
    request: Request,
    db: Session,
):

    query = db.query(models.Memberships)

    memberships_all = query.all()
    memberships_all = (
        [new_data.to_dict() for new_data in memberships_all]
        if memberships_all
        else memberships_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_all": memberships_all},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    community_id: Union[int, float] = raw_data.community_id
    type: str = raw_data.type
    reference_id: Union[int, float] = raw_data.reference_id
    reference_type: str = raw_data.reference_type
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "type": type,
        "is_read": is_read,
        "user_id": user_id,
        "community_id": community_id,
        "reference_id": reference_id,
        "created_at_dt": created_at_dt,
        "reference_type": reference_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    community_id: Union[int, float] = raw_data.community_id
    type: str = raw_data.type
    reference_id: Union[int, float] = raw_data.reference_id
    reference_type: str = raw_data.reference_type
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "type": type,
            "is_read": is_read,
            "user_id": user_id,
            "community_id": community_id,
            "reference_id": reference_id,
            "created_at_dt": created_at_dt,
            "reference_type": reference_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def get_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Memberships)
    query = query.filter(and_(models.Memberships.id == id))

    memberships_one = query.first()

    memberships_one = (
        (
            memberships_one.to_dict()
            if hasattr(memberships_one, "to_dict")
            else vars(memberships_one)
        )
        if memberships_one
        else memberships_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_one": memberships_one},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    channel_id: Union[int, float] = raw_data.channel_id
    community_id: Union[int, float] = raw_data.community_id
    author_id: Union[int, float] = raw_data.author_id
    content: str = raw_data.content
    attachment_url: str = raw_data.attachment_url
    is_pinned: Union[int, float] = raw_data.is_pinned
    is_deleted: Union[int, float] = raw_data.is_deleted
    pinned_by: Union[int, float] = raw_data.pinned_by
    pinned_at_dt: str = convert_to_datetime(raw_data.pinned_at_dt)
    edited_at_dt: str = convert_to_datetime(raw_data.edited_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "author_id": author_id,
        "is_pinned": is_pinned,
        "pinned_by": pinned_by,
        "channel_id": channel_id,
        "is_deleted": is_deleted,
        "community_id": community_id,
        "edited_at_dt": edited_at_dt,
        "pinned_at_dt": pinned_at_dt,
        "created_at_dt": created_at_dt,
        "attachment_url": attachment_url,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: str = raw_data.id
    channel_id: Union[int, float] = raw_data.channel_id
    community_id: Union[int, float] = raw_data.community_id
    author_id: Union[int, float] = raw_data.author_id
    content: str = raw_data.content
    attachment_url: str = raw_data.attachment_url
    is_pinned: Union[int, float] = raw_data.is_pinned
    is_deleted: Union[int, float] = raw_data.is_deleted
    pinned_by: Union[int, float] = raw_data.pinned_by
    pinned_at_dt: str = convert_to_datetime(raw_data.pinned_at_dt)
    edited_at_dt: str = convert_to_datetime(raw_data.edited_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "author_id": author_id,
            "is_pinned": is_pinned,
            "pinned_by": pinned_by,
            "channel_id": channel_id,
            "is_deleted": is_deleted,
            "community_id": community_id,
            "edited_at_dt": edited_at_dt,
            "pinned_at_dt": pinned_at_dt,
            "created_at_dt": created_at_dt,
            "attachment_url": attachment_url,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def delete_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_analytics_daily_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AnalyticsDailySnapshots)
    query = query.filter(and_(models.AnalyticsDailySnapshots.id == id))

    analytics_daily_snapshots_one = query.first()

    analytics_daily_snapshots_one = (
        (
            analytics_daily_snapshots_one.to_dict()
            if hasattr(analytics_daily_snapshots_one, "to_dict")
            else vars(analytics_daily_snapshots_one)
        )
        if analytics_daily_snapshots_one
        else analytics_daily_snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"analytics_daily_snapshots_one": analytics_daily_snapshots_one},
    }
    return res


async def post_analytics_daily_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostAnalyticsDailySnapshots,
):
    community_id: Union[int, float] = raw_data.community_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    total_members: Union[int, float] = raw_data.total_members
    active_users_count: Union[int, float] = raw_data.active_users_count
    new_members_count: Union[int, float] = raw_data.new_members_count
    total_messages_count: Union[int, float] = raw_data.total_messages_count
    moderation_actions_count: Union[int, float] = raw_data.moderation_actions_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "community_id": community_id,
        "created_at_dt": created_at_dt,
        "snapshot_date": snapshot_date,
        "total_members": total_members,
        "new_members_count": new_members_count,
        "active_users_count": active_users_count,
        "total_messages_count": total_messages_count,
        "moderation_actions_count": moderation_actions_count,
    }
    new_analytics_daily_snapshots = models.AnalyticsDailySnapshots(**record_to_be_added)
    db.add(new_analytics_daily_snapshots)
    db.commit()
    db.refresh(new_analytics_daily_snapshots)
    analytics_daily_snapshots_inserted_record = new_analytics_daily_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "analytics_daily_snapshots_inserted_record": analytics_daily_snapshots_inserted_record
        },
    }
    return res


async def put_analytics_daily_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAnalyticsDailySnapshotsId,
):
    id: str = raw_data.id
    community_id: Union[int, float] = raw_data.community_id
    snapshot_date: str = convert_to_datetime(raw_data.snapshot_date)
    total_members: Union[int, float] = raw_data.total_members
    active_users_count: Union[int, float] = raw_data.active_users_count
    new_members_count: Union[int, float] = raw_data.new_members_count
    total_messages_count: Union[int, float] = raw_data.total_messages_count
    moderation_actions_count: Union[int, float] = raw_data.moderation_actions_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AnalyticsDailySnapshots)
    query = query.filter(and_(models.AnalyticsDailySnapshots.id == id))
    analytics_daily_snapshots_edited_record = query.first()

    if analytics_daily_snapshots_edited_record:
        for key, value in {
            "id": id,
            "community_id": community_id,
            "created_at_dt": created_at_dt,
            "snapshot_date": snapshot_date,
            "total_members": total_members,
            "new_members_count": new_members_count,
            "active_users_count": active_users_count,
            "total_messages_count": total_messages_count,
            "moderation_actions_count": moderation_actions_count,
        }.items():
            setattr(analytics_daily_snapshots_edited_record, key, value)

        db.commit()

        db.refresh(analytics_daily_snapshots_edited_record)

        analytics_daily_snapshots_edited_record = (
            analytics_daily_snapshots_edited_record.to_dict()
            if hasattr(analytics_daily_snapshots_edited_record, "to_dict")
            else vars(analytics_daily_snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "analytics_daily_snapshots_edited_record": analytics_daily_snapshots_edited_record
        },
    }
    return res


async def delete_analytics_daily_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AnalyticsDailySnapshots)
    query = query.filter(and_(models.AnalyticsDailySnapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        analytics_daily_snapshots_deleted = record_to_delete.to_dict()
    else:
        analytics_daily_snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "analytics_daily_snapshots_deleted": analytics_daily_snapshots_deleted
        },
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_moderation_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.ModerationLogs)

    moderation_logs_all = query.all()
    moderation_logs_all = (
        [new_data.to_dict() for new_data in moderation_logs_all]
        if moderation_logs_all
        else moderation_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_logs_all": moderation_logs_all},
    }
    return res


async def get_moderation_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ModerationLogs)
    query = query.filter(and_(models.ModerationLogs.id == id))

    moderation_logs_one = query.first()

    moderation_logs_one = (
        (
            moderation_logs_one.to_dict()
            if hasattr(moderation_logs_one, "to_dict")
            else vars(moderation_logs_one)
        )
        if moderation_logs_one
        else moderation_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_logs_one": moderation_logs_one},
    }
    return res


async def post_moderation_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostModerationLogs,
):
    community_id: Union[int, float] = raw_data.community_id
    admin_id: Union[int, float] = raw_data.admin_id
    target_user_id: Union[int, float] = raw_data.target_user_id
    target_message_id: Union[int, float] = raw_data.target_message_id
    action: str = raw_data.action
    reason: str = raw_data.reason
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "action": action,
        "reason": reason,
        "admin_id": admin_id,
        "community_id": community_id,
        "created_at_dt": created_at_dt,
        "target_user_id": target_user_id,
        "duration_minutes": duration_minutes,
        "target_message_id": target_message_id,
    }
    new_moderation_logs = models.ModerationLogs(**record_to_be_added)
    db.add(new_moderation_logs)
    db.commit()
    db.refresh(new_moderation_logs)
    moderation_logs_inserted_record = new_moderation_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_logs_inserted_record": moderation_logs_inserted_record},
    }
    return res


async def put_moderation_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutModerationLogsId,
):
    id: str = raw_data.id
    community_id: Union[int, float] = raw_data.community_id
    admin_id: Union[int, float] = raw_data.admin_id
    target_user_id: Union[int, float] = raw_data.target_user_id
    target_message_id: Union[int, float] = raw_data.target_message_id
    action: str = raw_data.action
    reason: str = raw_data.reason
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ModerationLogs)
    query = query.filter(and_(models.ModerationLogs.id == id))
    moderation_logs_edited_record = query.first()

    if moderation_logs_edited_record:
        for key, value in {
            "id": id,
            "action": action,
            "reason": reason,
            "admin_id": admin_id,
            "community_id": community_id,
            "created_at_dt": created_at_dt,
            "target_user_id": target_user_id,
            "duration_minutes": duration_minutes,
            "target_message_id": target_message_id,
        }.items():
            setattr(moderation_logs_edited_record, key, value)

        db.commit()

        db.refresh(moderation_logs_edited_record)

        moderation_logs_edited_record = (
            moderation_logs_edited_record.to_dict()
            if hasattr(moderation_logs_edited_record, "to_dict")
            else vars(moderation_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_logs_edited_record": moderation_logs_edited_record},
    }
    return res


async def get_communities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Communities)
    query = query.filter(and_(models.Communities.id == id))

    communities_one = query.first()

    communities_one = (
        (
            communities_one.to_dict()
            if hasattr(communities_one, "to_dict")
            else vars(communities_one)
        )
        if communities_one
        else communities_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"communities_one": communities_one},
    }
    return res


async def post_communities(
    request: Request,
    db: Session,
    raw_data: schemas.PostCommunities,
):
    name: str = raw_data.name
    description: str = raw_data.description
    invite_code: str = raw_data.invite_code
    logo_url: str = raw_data.logo_url
    created_by: Union[int, float] = raw_data.created_by
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "logo_url": logo_url,
        "is_active": is_active,
        "created_by": created_by,
        "description": description,
        "invite_code": invite_code,
        "created_at_dt": created_at_dt,
    }
    new_communities = models.Communities(**record_to_be_added)
    db.add(new_communities)
    db.commit()
    db.refresh(new_communities)
    communities_inserted_record = new_communities.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"communities_inserted_record": communities_inserted_record},
    }
    return res


async def put_communities_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommunitiesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    invite_code: str = raw_data.invite_code
    logo_url: str = raw_data.logo_url
    created_by: Union[int, float] = raw_data.created_by
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Communities)
    query = query.filter(and_(models.Communities.id == id))
    communities_edited_record = query.first()

    if communities_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "logo_url": logo_url,
            "is_active": is_active,
            "created_by": created_by,
            "description": description,
            "invite_code": invite_code,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(communities_edited_record, key, value)

        db.commit()

        db.refresh(communities_edited_record)

        communities_edited_record = (
            communities_edited_record.to_dict()
            if hasattr(communities_edited_record, "to_dict")
            else vars(communities_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"communities_edited_record": communities_edited_record},
    }
    return res


async def delete_communities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Communities)
    query = query.filter(and_(models.Communities.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        communities_deleted = record_to_delete.to_dict()
    else:
        communities_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"communities_deleted": communities_deleted},
    }
    return res


async def get_channels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Channels)
    query = query.filter(and_(models.Channels.id == id))

    channels_one = query.first()

    channels_one = (
        (
            channels_one.to_dict()
            if hasattr(channels_one, "to_dict")
            else vars(channels_one)
        )
        if channels_one
        else channels_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channels_one": channels_one},
    }
    return res


async def post_channels(
    request: Request,
    db: Session,
    raw_data: schemas.PostChannels,
):
    community_id: Union[int, float] = raw_data.community_id
    name: str = raw_data.name
    description: str = raw_data.description
    is_default: Union[int, float] = raw_data.is_default
    is_archived: Union[int, float] = raw_data.is_archived
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_default": is_default,
        "description": description,
        "is_archived": is_archived,
        "community_id": community_id,
        "created_at_dt": created_at_dt,
    }
    new_channels = models.Channels(**record_to_be_added)
    db.add(new_channels)
    db.commit()
    db.refresh(new_channels)
    channels_inserted_record = new_channels.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channels_inserted_record": channels_inserted_record},
    }
    return res


async def put_channels_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChannelsId,
):
    id: str = raw_data.id
    community_id: Union[int, float] = raw_data.community_id
    name: str = raw_data.name
    description: str = raw_data.description
    is_default: Union[int, float] = raw_data.is_default
    is_archived: Union[int, float] = raw_data.is_archived
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Channels)
    query = query.filter(and_(models.Channels.id == id))
    channels_edited_record = query.first()

    if channels_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_default": is_default,
            "description": description,
            "is_archived": is_archived,
            "community_id": community_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(channels_edited_record, key, value)

        db.commit()

        db.refresh(channels_edited_record)

        channels_edited_record = (
            channels_edited_record.to_dict()
            if hasattr(channels_edited_record, "to_dict")
            else vars(channels_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channels_edited_record": channels_edited_record},
    }
    return res


async def delete_channels_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Channels)
    query = query.filter(and_(models.Channels.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        channels_deleted = record_to_delete.to_dict()
    else:
        channels_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"channels_deleted": channels_deleted},
    }
    return res


async def post_memberships(
    request: Request,
    db: Session,
    raw_data: schemas.PostMemberships,
):
    user_id: Union[int, float] = raw_data.user_id
    community_id: Union[int, float] = raw_data.community_id
    member_role: str = raw_data.member_role
    status: str = raw_data.status
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "member_role": member_role,
        "community_id": community_id,
        "joined_at_dt": joined_at_dt,
    }
    new_memberships = models.Memberships(**record_to_be_added)
    db.add(new_memberships)
    db.commit()
    db.refresh(new_memberships)
    memberships_inserted_record = new_memberships.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_inserted_record": memberships_inserted_record},
    }
    return res


async def get_message_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.MessageReactions)

    message_reactions_all = query.all()
    message_reactions_all = (
        [new_data.to_dict() for new_data in message_reactions_all]
        if message_reactions_all
        else message_reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_all": message_reactions_all},
    }
    return res


async def get_message_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))

    message_reactions_one = query.first()

    message_reactions_one = (
        (
            message_reactions_one.to_dict()
            if hasattr(message_reactions_one, "to_dict")
            else vars(message_reactions_one)
        )
        if message_reactions_one
        else message_reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_one": message_reactions_one},
    }
    return res


async def put_memberships_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMembershipsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    community_id: Union[int, float] = raw_data.community_id
    member_role: str = raw_data.member_role
    status: str = raw_data.status
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    query = db.query(models.Memberships)
    query = query.filter(and_(models.Memberships.id == id))
    memberships_edited_record = query.first()

    if memberships_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "member_role": member_role,
            "community_id": community_id,
            "joined_at_dt": joined_at_dt,
        }.items():
            setattr(memberships_edited_record, key, value)

        db.commit()

        db.refresh(memberships_edited_record)

        memberships_edited_record = (
            memberships_edited_record.to_dict()
            if hasattr(memberships_edited_record, "to_dict")
            else vars(memberships_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_edited_record": memberships_edited_record},
    }
    return res


async def delete_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Memberships)
    query = query.filter(and_(models.Memberships.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        memberships_deleted = record_to_delete.to_dict()
    else:
        memberships_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_deleted": memberships_deleted},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    last_active_at_dt: str = convert_to_datetime(raw_data.last_active_at_dt)

    record_to_be_added = {
        "bio": bio,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "display_name": display_name,
        "last_active_at_dt": last_active_at_dt,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    last_active_at_dt: str = convert_to_datetime(raw_data.last_active_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "display_name": display_name,
            "last_active_at_dt": last_active_at_dt,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def post_message_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessageReactions,
):
    message_id: Union[int, float] = raw_data.message_id
    user_id: Union[int, float] = raw_data.user_id
    emoji: str = raw_data.emoji
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "emoji": emoji,
        "user_id": user_id,
        "message_id": message_id,
        "created_at_dt": created_at_dt,
    }
    new_message_reactions = models.MessageReactions(**record_to_be_added)
    db.add(new_message_reactions)
    db.commit()
    db.refresh(new_message_reactions)
    message_reactions_inserted_record = new_message_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "message_reactions_inserted_record": message_reactions_inserted_record
        },
    }
    return res


async def put_message_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessageReactionsId,
):
    id: str = raw_data.id
    message_id: Union[int, float] = raw_data.message_id
    user_id: Union[int, float] = raw_data.user_id
    emoji: str = raw_data.emoji
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))
    message_reactions_edited_record = query.first()

    if message_reactions_edited_record:
        for key, value in {
            "id": id,
            "emoji": emoji,
            "user_id": user_id,
            "message_id": message_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(message_reactions_edited_record, key, value)

        db.commit()

        db.refresh(message_reactions_edited_record)

        message_reactions_edited_record = (
            message_reactions_edited_record.to_dict()
            if hasattr(message_reactions_edited_record, "to_dict")
            else vars(message_reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_edited_record": message_reactions_edited_record},
    }
    return res


async def delete_message_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        message_reactions_deleted = record_to_delete.to_dict()
    else:
        message_reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_deleted": message_reactions_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def delete_moderation_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ModerationLogs)
    query = query.filter(and_(models.ModerationLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        moderation_logs_deleted = record_to_delete.to_dict()
    else:
        moderation_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"moderation_logs_deleted": moderation_logs_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """KSNsQLFAPuC_4xJm3IzEA8fvDVr-so5H2rtvVU4Pyig=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
