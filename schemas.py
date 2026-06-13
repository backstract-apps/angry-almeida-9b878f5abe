from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AnalyticsChannelStats(BaseModel):
    channel_id: int
    community_id: int
    snapshot_date: str
    messages_count: int
    active_users_count: int
    peak_hour: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadAnalyticsChannelStats(BaseModel):
    channel_id: int
    community_id: int
    snapshot_date: str
    messages_count: int
    active_users_count: int
    peak_hour: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AnalyticsDailySnapshots(BaseModel):
    community_id: int
    snapshot_date: str
    total_members: int
    active_users_count: int
    new_members_count: int
    total_messages_count: int
    moderation_actions_count: int
    created_at_dt: Optional[Any]=None


class ReadAnalyticsDailySnapshots(BaseModel):
    community_id: int
    snapshot_date: str
    total_members: int
    active_users_count: int
    new_members_count: int
    total_messages_count: int
    moderation_actions_count: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChannelNotificationPrefs(BaseModel):
    user_id: int
    channel_id: int
    is_muted: int
    notify_mentions_only: int
    updated_at_dt: Optional[Any]=None


class ReadChannelNotificationPrefs(BaseModel):
    user_id: int
    channel_id: int
    is_muted: int
    notify_mentions_only: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Channels(BaseModel):
    community_id: int
    name: str
    description: Optional[str]=None
    is_default: int
    is_archived: int
    created_at_dt: Optional[Any]=None


class ReadChannels(BaseModel):
    community_id: int
    name: str
    description: Optional[str]=None
    is_default: int
    is_archived: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Communities(BaseModel):
    name: str
    description: Optional[str]=None
    invite_code: str
    logo_url: Optional[str]=None
    created_by: int
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadCommunities(BaseModel):
    name: str
    description: Optional[str]=None
    invite_code: str
    logo_url: Optional[str]=None
    created_by: int
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Memberships(BaseModel):
    user_id: int
    community_id: int
    member_role: str
    status: str
    joined_at_dt: Optional[Any]=None


class ReadMemberships(BaseModel):
    user_id: int
    community_id: int
    member_role: str
    status: str
    joined_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MessageReactions(BaseModel):
    message_id: int
    user_id: int
    emoji: str
    created_at_dt: Optional[Any]=None


class ReadMessageReactions(BaseModel):
    message_id: int
    user_id: int
    emoji: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Messages(BaseModel):
    channel_id: int
    community_id: int
    author_id: int
    content: str
    attachment_url: Optional[str]=None
    is_pinned: int
    is_deleted: int
    pinned_by: Optional[Union[int, float]]=None
    pinned_at_dt: Optional[Any]=None
    edited_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadMessages(BaseModel):
    channel_id: int
    community_id: int
    author_id: int
    content: str
    attachment_url: Optional[str]=None
    is_pinned: int
    is_deleted: int
    pinned_by: Optional[Union[int, float]]=None
    pinned_at_dt: Optional[Any]=None
    edited_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ModerationLogs(BaseModel):
    community_id: int
    admin_id: int
    target_user_id: Optional[Union[int, float]]=None
    target_message_id: Optional[Union[int, float]]=None
    action: str
    reason: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadModerationLogs(BaseModel):
    community_id: int
    admin_id: int
    target_user_id: Optional[Union[int, float]]=None
    target_message_id: Optional[Union[int, float]]=None
    action: str
    reason: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    community_id: Optional[Union[int, float]]=None
    type: str
    reference_id: Optional[Union[int, float]]=None
    reference_type: Optional[str]=None
    body: Optional[str]=None
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    community_id: Optional[Union[int, float]]=None
    type: str
    reference_id: Optional[Union[int, float]]=None
    reference_type: Optional[str]=None
    body: Optional[str]=None
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    display_name: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    last_active_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    display_name: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    last_active_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserSettings(BaseModel):
    user_id: int
    dark_mode: int
    language: str
    notify_mentions: int
    notify_pins: int
    notify_admin_actions: int
    updated_at_dt: Optional[Any]=None


class ReadUserSettings(BaseModel):
    user_id: int
    dark_mode: int
    language: str
    notify_mentions: int
    notify_pins: int
    notify_admin_actions: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostChannelNotificationPrefs(BaseModel):
    user_id: Union[int, float] = Field(...)
    channel_id: Union[int, float] = Field(...)
    is_muted: Union[int, float] = Field(...)
    notify_mentions_only: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChannelNotificationPrefsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    channel_id: int = Field(...)
    is_muted: int = Field(...)
    notify_mentions_only: int = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserSettings(BaseModel):
    user_id: int = Field(...)
    dark_mode: int = Field(...)
    language: str = Field(..., max_length=10)
    notify_mentions: int = Field(...)
    notify_pins: int = Field(...)
    notify_admin_actions: int = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    dark_mode: int = Field(...)
    language: str = Field(..., max_length=10)
    notify_mentions: int = Field(...)
    notify_pins: int = Field(...)
    notify_admin_actions: int = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAnalyticsChannelStats(BaseModel):
    channel_id: int = Field(...)
    community_id: int = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    messages_count: int = Field(...)
    active_users_count: int = Field(...)
    peak_hour: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAnalyticsChannelStatsId(BaseModel):
    id: str = Field(..., max_length=100)
    channel_id: int = Field(...)
    community_id: int = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    messages_count: int = Field(...)
    active_users_count: int = Field(...)
    peak_hour: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: int = Field(...)
    community_id: Optional[int]=None
    type: str = Field(..., max_length=50)
    reference_id: Optional[int]=None
    reference_type: Optional[str]=None
    body: Optional[str]=None
    is_read: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    community_id: Optional[int]=None
    type: str = Field(..., max_length=50)
    reference_id: Optional[int]=None
    reference_type: Optional[str]=None
    body: Optional[str]=None
    is_read: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessages(BaseModel):
    channel_id: int = Field(...)
    community_id: int = Field(...)
    author_id: int = Field(...)
    content: str = Field(..., max_length=100)
    attachment_url: Optional[str]=None
    is_pinned: int = Field(...)
    is_deleted: int = Field(...)
    pinned_by: Optional[int]=None
    pinned_at_dt: Optional[str]=None
    edited_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    channel_id: int = Field(...)
    community_id: int = Field(...)
    author_id: int = Field(...)
    content: str = Field(..., max_length=100)
    attachment_url: Optional[str]=None
    is_pinned: int = Field(...)
    is_deleted: int = Field(...)
    pinned_by: Optional[int]=None
    pinned_at_dt: Optional[str]=None
    edited_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAnalyticsDailySnapshots(BaseModel):
    community_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    total_members: Union[int, float] = Field(...)
    active_users_count: Union[int, float] = Field(...)
    new_members_count: Union[int, float] = Field(...)
    total_messages_count: Union[int, float] = Field(...)
    moderation_actions_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAnalyticsDailySnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    community_id: Union[int, float] = Field(...)
    snapshot_date: str = Field(..., max_length=100)
    total_members: Union[int, float] = Field(...)
    active_users_count: Union[int, float] = Field(...)
    new_members_count: Union[int, float] = Field(...)
    total_messages_count: Union[int, float] = Field(...)
    moderation_actions_count: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostModerationLogs(BaseModel):
    community_id: Union[int, float] = Field(...)
    admin_id: Union[int, float] = Field(...)
    target_user_id: Optional[Union[int, float]]=None
    target_message_id: Optional[Union[int, float]]=None
    action: str = Field(..., max_length=50)
    reason: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutModerationLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    community_id: Union[int, float] = Field(...)
    admin_id: Union[int, float] = Field(...)
    target_user_id: Optional[Union[int, float]]=None
    target_message_id: Optional[Union[int, float]]=None
    action: str = Field(..., max_length=50)
    reason: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCommunities(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    invite_code: str = Field(..., max_length=20)
    logo_url: Optional[str]=None
    created_by: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommunitiesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    invite_code: str = Field(..., max_length=20)
    logo_url: Optional[str]=None
    created_by: Union[int, float] = Field(...)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChannels(BaseModel):
    community_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    is_default: Union[int, float] = Field(...)
    is_archived: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChannelsId(BaseModel):
    id: str = Field(..., max_length=100)
    community_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    is_default: Union[int, float] = Field(...)
    is_archived: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMemberships(BaseModel):
    user_id: Union[int, float] = Field(...)
    community_id: Union[int, float] = Field(...)
    member_role: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMembershipsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    community_id: Union[int, float] = Field(...)
    member_role: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    last_active_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=100)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    last_active_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessageReactions(BaseModel):
    message_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    emoji: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessageReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    message_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    emoji: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetChannelNotificationPrefsIdQueryParams(BaseModel):
    """Query parameter validation for get_channel_notification_prefs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAnalyticsChannelStatsIdQueryParams(BaseModel):
    """Query parameter validation for get_analytics_channel_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChannelNotificationPrefsIdQueryParams(BaseModel):
    """Query parameter validation for delete_channel_notification_prefs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAnalyticsChannelStatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_analytics_channel_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for get_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAnalyticsDailySnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_analytics_daily_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAnalyticsDailySnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_analytics_daily_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetModerationLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_moderation_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommunitiesIdQueryParams(BaseModel):
    """Query parameter validation for get_communities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommunitiesIdQueryParams(BaseModel):
    """Query parameter validation for delete_communities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChannelsIdQueryParams(BaseModel):
    """Query parameter validation for get_channels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChannelsIdQueryParams(BaseModel):
    """Query parameter validation for delete_channels_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessageReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_message_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessageReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_message_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteModerationLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_moderation_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
