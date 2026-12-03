import json
from datetime import datetime
from sqlalchemy import (
    Column, String, Text, Integer, Float, Boolean, DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin, generate_uuid

class User(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "users"

    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=True)
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)

    channels = relationship("Channel", back_populates="owner", cascade="all, delete-orphan")


class Channel(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "channels"

    owner_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    name = Column(String(255), nullable=False)
    platform = Column(String(50), default="YouTube")  # YouTube, Instagram, Multi
    niche = Column(String(100), default="Tech & AI")
    description = Column(Text, nullable=True)
    target_audience = Column(String(255), default="Creators, developers, and tech enthusiasts")
    language = Column(String(10), default="en")
    content_pillars = Column(JSON, default=list)  # list of strings
    tone = Column(String(100), default="Engaging, authoritative, energetic")
    branding_guidelines = Column(Text, nullable=True)
    visual_identity = Column(JSON, default=dict)  # colors, fonts
    logo_url = Column(String(500), nullable=True)
    intro_outro_config = Column(JSON, default=dict)
    preferred_styles = Column(JSON, default=lambda: ["Cinematic", "3D Motion"])
    preferred_voice_id = Column(String(100), nullable=True)

    owner = relationship("User", back_populates="channels")
    scripts = relationship("Script", back_populates="channel")
    video_projects = relationship("VideoProject", back_populates="channel")
    content_ideas = relationship("ContentIdea", back_populates="channel")


class TrendSource(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "trend_sources"

    name = Column(String(100), nullable=False)  # YouTube API, Instagram API, RSS, Manual
    source_type = Column(String(50), nullable=False)  # YOUTUBE, INSTAGRAM, URL_IMPORT, MOCK
    is_active = Column(Boolean, default=True)
    config = Column(JSON, default=dict)

    trends = relationship("Trend", back_populates="source")


class Trend(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "trends"

    source_id = Column(String(36), ForeignKey("trend_sources.id"), nullable=True)
    external_id = Column(String(100), index=True, nullable=True)
    platform = Column(String(50), default="YouTube")  # YouTube, Instagram
    format = Column(String(50), default="Long-form")  # Long-form, Shorts, Reels
    title = Column(String(500), nullable=False)
    channel_title = Column(String(255), nullable=False)
    channel_external_id = Column(String(100), nullable=True)
    channel_avatar_url = Column(String(500), nullable=True)
    url = Column(String(1000), nullable=False)
    thumbnail_url = Column(String(1000), nullable=True)
    duration = Column(String(50), default="10:00")
    duration_seconds = Column(Integer, default=600)
    published_at = Column(DateTime, default=datetime.utcnow)
    
    # Metrics
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    engagement_rate = Column(Float, default=0.0)
    trend_score = Column(Float, default=0.0, index=True)
    velocity_score = Column(Float, default=0.0)  # Views per hour since publish
    
    # Categorization & Demographics
    region = Column(String(10), default="US")
    category = Column(String(100), default="Science & Technology")
    language = Column(String(10), default="en")
    estimated_target_audience = Column(String(255), default="Adults 18-35")
    is_mock = Column(Boolean, default=False)
    
    source = relationship("TrendSource", back_populates="trends")
    metric_snapshots = relationship("TrendMetricSnapshot", back_populates="trend", cascade="all, delete-orphan")
    analysis = relationship("TrendAnalysis", back_populates="trend", uselist=False, cascade="all, delete-orphan")
    ideas = relationship("ContentIdea", back_populates="trend")


class TrendMetricSnapshot(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "trend_metric_snapshots"

    trend_id = Column(String(36), ForeignKey("trends.id"), nullable=False, index=True)
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    snapshot_time = Column(DateTime, default=datetime.utcnow, index=True)

    trend = relationship("Trend", back_populates="metric_snapshots")


class TrendAnalysis(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "trend_analyses"

    trend_id = Column(String(36), ForeignKey("trends.id"), unique=True, nullable=False)
    hook_analysis = Column(Text, nullable=True)
    content_structure = Column(JSON, default=dict)
    storytelling_technique = Column(Text, nullable=True)
    target_audience = Column(Text, nullable=True)
    emotional_triggers = Column(JSON, default=list)
    visual_style = Column(Text, nullable=True)
    narration_style = Column(Text, nullable=True)
    engagement_strategy = Column(Text, nullable=True)
    creation_potential_score = Column(Float, default=8.5)
    actionable_recommendations = Column(JSON, default=list)
    suggested_video_angles = Column(JSON, default=list)
    raw_response = Column(JSON, default=dict)

    trend = relationship("Trend", back_populates="analysis")


class ContentIdea(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "content_ideas"

    channel_id = Column(String(36), ForeignKey("channels.id"), nullable=True)
    trend_id = Column(String(36), ForeignKey("trends.id"), nullable=True)
    title = Column(String(500), nullable=False)
    hook = Column(Text, nullable=True)
    concept = Column(Text, nullable=True)
    target_platform = Column(String(50), default="YouTube")
    format = Column(String(50), default="Long-form")
    target_duration = Column(String(50), default="8-12 min")
    estimated_virality_score = Column(Float, default=80.0)
    status = Column(String(50), default="SAVED")  # SAVED, SCRIPTED, DISCARDED
    tags = Column(JSON, default=list)

    channel = relationship("Channel", back_populates="content_ideas")
    trend = relationship("Trend", back_populates="ideas")
    scripts = relationship("Script", back_populates="origin_idea")


class PromptProfile(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "prompt_profiles"

    channel_id = Column(String(36), ForeignKey("channels.id"), nullable=True)
    prompt_key = Column(String(120), unique=True, nullable=True, index=True)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    template = Column(Text, nullable=False)
    default_template = Column(Text, nullable=True)
    variables = Column(JSON, default=list)  # list of variable names e.g. ["title", "niche"]
    examples = Column(JSON, default=list)
    is_default = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    version = Column(Integer, default=1)

    versions = relationship("PromptVersion", back_populates="profile", cascade="all, delete-orphan")


class PromptVersion(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "prompt_versions"

    profile_id = Column(String(36), ForeignKey("prompt_profiles.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    template = Column(Text, nullable=False)
    change_summary = Column(String(500), nullable=True)

    profile = relationship("PromptProfile", back_populates="versions")


class Script(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "scripts"

    channel_id = Column(String(36), ForeignKey("channels.id"), nullable=True)
    trend_id = Column(String(36), ForeignKey("trends.id"), nullable=True)
    origin_idea_id = Column(String(36), ForeignKey("content_ideas.id"), nullable=True)
    
    title = Column(String(500), nullable=False)
    alternative_titles = Column(JSON, default=list)
    topic = Column(String(500), nullable=True)
    target_platform = Column(String(50), default="YouTube")
    video_format = Column(String(50), default="Long-form")
    target_duration = Column(String(50), default="10 min")
    language = Column(String(10), default="en")
    tone = Column(String(100), default="Cinematic & Authoritative")
    storytelling_style = Column(String(100), default="Three-Act Narrative")
    narration_perspective = Column(String(50), default="Third Person")
    hook_style = Column(String(100), default="Shocking Statistic / Bold Claim")
    call_to_action = Column(String(255), default="Subscribe and comment your thoughts")
    
    opening_hook = Column(Text, nullable=True)
    introduction = Column(Text, nullable=True)
    main_content = Column(Text, nullable=True)
    ending = Column(Text, nullable=True)
    
    description = Column(Text, nullable=True)
    hashtags = Column(JSON, default=list)
    seo_keywords = Column(JSON, default=list)
    fact_check_notes = Column(JSON, default=list)
    master_theme = Column(JSON, nullable=True)
    status = Column(String(50), default="DRAFT")  # DRAFT, APPROVED, REJECTED, CONVERTED_TO_VIDEO
    
    channel = relationship("Channel", back_populates="scripts")
    origin_idea = relationship("ContentIdea", back_populates="scripts")
    versions = relationship("ScriptVersion", back_populates="script", cascade="all, delete-orphan")
    scenes = relationship("ScriptScene", back_populates="script", order_by="ScriptScene.scene_number", cascade="all, delete-orphan")
    video_projects = relationship("VideoProject", back_populates="script")


class ScriptVersion(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "script_versions"

    script_id = Column(String(36), ForeignKey("scripts.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    content_json = Column(JSON, nullable=False)
    notes = Column(String(500), nullable=True)

    script = relationship("Script", back_populates="versions")


class ScriptScene(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "script_scenes"

    script_id = Column(String(36), ForeignKey("scripts.id"), nullable=False, index=True)
    scene_number = Column(Integer, nullable=False)
    narration = Column(Text, nullable=True)
    dialogue = Column(Text, nullable=True)
    visual_description = Column(Text, nullable=True)
    environment = Column(Text, nullable=True)
    action = Column(Text, nullable=True)
    camera_movement = Column(String(255), nullable=True)
    on_screen_text = Column(String(500), nullable=True)
    sound_effects = Column(String(255), nullable=True)
    background_music = Column(String(255), nullable=True)
    transition = Column(String(100), default="Cut")
    estimated_duration_seconds = Column(Float, default=5.0)

    script = relationship("Script", back_populates="scenes")


class VideoProject(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "video_projects"

    channel_id = Column(String(36), ForeignKey("channels.id"), nullable=True)
    script_id = Column(String(36), ForeignKey("scripts.id"), nullable=True)
    
    title = Column(String(500), nullable=False)
    workflow_type = Column(String(50), default="SCRIPT_TO_VIDEO")  # SCRIPT_TO_VIDEO, PROMPT_TO_VIDEO
    aspect_ratio = Column(String(20), default="16:9")  # 16:9, 9:16, 1:1
    resolution = Column(String(20), default="1080p")  # 720p, 1080p, 4K
    style_preset = Column(String(100), default="stick-explainer")
    master_theme = Column(JSON, nullable=True)
    language = Column(String(20), default="en")
    voice_id = Column(String(100), nullable=True)
    fps = Column(Integer, default=30)
    status = Column(String(50), default="DRAFT")  # DRAFT, GENERATING, READY_FOR_REVIEW, APPROVED, COMPLETED
    
    # Prompt to video fields
    raw_prompt = Column(Text, nullable=True)
    refined_prompt = Column(Text, nullable=True)
    
    rendered_video_url = Column(String(1000), nullable=True)
    thumbnail_url = Column(String(1000), nullable=True)
    total_duration_seconds = Column(Float, default=0.0)

    channel = relationship("Channel", back_populates="video_projects")
    script = relationship("Script", back_populates="video_projects")
    scenes = relationship("VideoScene", back_populates="video_project", order_by="VideoScene.scene_number", cascade="all, delete-orphan")
    jobs = relationship("BackgroundJob", back_populates="video_project")


class VideoScene(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "video_scenes"

    video_project_id = Column(String(36), ForeignKey("video_projects.id"), nullable=False, index=True)
    scene_number = Column(Integer, nullable=False)
    narration = Column(Text, nullable=True)
    dialogue = Column(Text, nullable=True)
    visual_prompt = Column(Text, nullable=False)
    refined_prompt = Column(Text, nullable=True)
    environment = Column(Text, nullable=True)
    action = Column(Text, nullable=True)
    camera_movement = Column(String(255), nullable=True)
    
    reference_image_url = Column(String(1000), nullable=True)
    generated_video_url = Column(String(1000), nullable=True)
    audio_url = Column(String(1000), nullable=True)
    subtitle_text = Column(String(500), nullable=True)
    transition = Column(String(100), default="Cut")
    duration_seconds = Column(Float, default=5.0)
    
    status = Column(String(50), default="PENDING")  # PENDING, GENERATING, COMPLETED, FAILED
    generation_history = Column(JSON, default=list)  # previous video and prompt attempts

    video_project = relationship("VideoProject", back_populates="scenes")


class GeneratedAsset(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "generated_assets"

    channel_id = Column(String(36), ForeignKey("channels.id"), nullable=True)
    name = Column(String(255), nullable=False)
    asset_type = Column(String(50), nullable=False)  # IMAGE, VIDEO, AUDIO, CHARACTER, VOICE_PROFILE, BGM, SFX
    file_path = Column(String(1000), nullable=False)
    url = Column(String(1000), nullable=False)
    file_size = Column(Integer, default=0)
    mime_type = Column(String(100), nullable=False)
    metadata_json = Column(JSON, default=dict)


class Character(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "characters"

    channel_id = Column(String(36), ForeignKey("channels.id"), nullable=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    visual_style = Column(String(100), default="Cinematic 3D")
    clothing = Column(String(255), nullable=True)
    avatar_image_url = Column(String(1000), nullable=True)
    reference_images = Column(JSON, default=list)  # list of URLs
    consistent_seed = Column(Integer, nullable=True)
    associated_voice_id = Column(String(100), nullable=True)


class VoiceProfile(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "voice_profiles"

    channel_id = Column(String(36), ForeignKey("channels.id"), nullable=True)
    name = Column(String(255), nullable=False)
    provider = Column(String(100), default="Mock TTS")  # ElevenLabs, Mock TTS, OpenAI
    voice_external_id = Column(String(100), nullable=True)
    gender = Column(String(20), default="Neutral")
    accent = Column(String(50), default="American")
    preview_audio_url = Column(String(1000), nullable=True)
    is_default = Column(Boolean, default=False)


class AIProviderConfig(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "ai_provider_configs"

    name = Column(String(100), unique=True, nullable=False)
    provider_type = Column(String(50), nullable=False)  # LLM, IMAGE, VIDEO, AUDIO
    adapter_key = Column(String(100), nullable=False)  # antigravity_cli, mock, openai, etc.
    is_enabled = Column(Boolean, default=True)
    is_default = Column(Boolean, default=False)
    config_json = Column(JSON, default=dict)  # api keys masked or paths
    health_status = Column(String(50), default="HEALTHY")  # HEALTHY, DEGRADED, OFFLINE, UNCHECKED
    last_checked_at = Column(DateTime, nullable=True)
    concurrency_limit = Column(Integer, default=5)

    models = relationship("AIModelConfig", back_populates="provider", cascade="all, delete-orphan")


class AIModelConfig(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "ai_model_configs"

    provider_id = Column(String(36), ForeignKey("ai_provider_configs.id"), nullable=False)
    model_name = Column(String(100), nullable=False)
    display_name = Column(String(100), nullable=False)
    task_types = Column(JSON, default=list)  # ["trend_analysis", "script_generation", "refinement"]
    is_default_for_task = Column(Boolean, default=False)
    max_tokens = Column(Integer, default=4096)
    supports_streaming = Column(Boolean, default=False)

    provider = relationship("AIProviderConfig", back_populates="models")


class BackgroundJob(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "background_jobs"

    job_type = Column(String(100), nullable=False)  # TREND_DISCOVERY, SCRIPT_GEN, VIDEO_RENDER, SCENE_GEN
    status = Column(String(50), default="PENDING", index=True)  # PENDING, QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED
    progress = Column(Integer, default=0)  # 0 to 100
    video_project_id = Column(String(36), ForeignKey("video_projects.id"), nullable=True)
    provider_name = Column(String(100), nullable=True)
    model_name = Column(String(100), nullable=True)
    
    error_message = Column(Text, nullable=True)
    result_json = Column(JSON, default=dict)
    execution_logs = Column(JSON, default=list)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    video_project = relationship("VideoProject", back_populates="jobs")


class AutomationSchedule(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "automation_schedules"

    name = Column(String(255), nullable=False)
    schedule_type = Column(String(50), default="TREND_RESEARCH")  # TREND_RESEARCH, SCRIPT_GEN, AUTO_RENDER
    cron_expression = Column(String(100), nullable=True)  # e.g. "0 9 * * *"
    interval_minutes = Column(Integer, nullable=True)  # e.g. 1440
    is_enabled = Column(Boolean, default=True)
    config = Column(JSON, default=dict)
    last_run_at = Column(DateTime, nullable=True)
    next_run_at = Column(DateTime, nullable=True)


class AutomationRule(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "automation_rules"

    name = Column(String(255), nullable=False)
    trigger_event = Column(String(100), nullable=False)  # TREND_THRESHOLD, SCRIPT_FINISHED, RENDER_COMPLETED
    condition_json = Column(JSON, default=dict)  # {"min_score": 85.0, "category": "Tech"}
    action_json = Column(JSON, default=dict)  # {"action": "NOTIFY", "target": "email"}
    is_enabled = Column(Boolean, default=True)


class NotificationRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "notification_records"

    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    notification_type = Column(String(50), default="INFO")  # INFO, SUCCESS, WARNING, ERROR
    is_read = Column(Boolean, default=False)
    metadata_json = Column(JSON, default=dict)


class PublishingJob(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "publishing_jobs"

    channel_id = Column(String(36), ForeignKey("channels.id"), nullable=False)
    video_project_id = Column(String(36), ForeignKey("video_projects.id"), nullable=False)
    platform = Column(String(50), default="YouTube")
    status = Column(String(50), default="PENDING_APPROVAL")  # PENDING_APPROVAL, SCHEDULED, PUBLISHED, FAILED
    scheduled_at = Column(DateTime, nullable=True)
    published_at = Column(DateTime, nullable=True)
    external_video_id = Column(String(100), nullable=True)
    metadata_json = Column(JSON, default=dict)  # title, description, tags, categoryId, privacyStatus
    error_message = Column(Text, nullable=True)


class AnalyticsSnapshot(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "analytics_snapshots"

    channel_id = Column(String(36), ForeignKey("channels.id"), nullable=False)
    publishing_job_id = Column(String(36), ForeignKey("publishing_jobs.id"), nullable=True)
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    retention_rate = Column(Float, default=0.0)
    snapshot_time = Column(DateTime, default=datetime.utcnow)


class PlatformConnection(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "platform_connections"

    platform = Column(String(50), nullable=False)  # YouTube, Instagram
    account_name = Column(String(255), nullable=False)
    credentials_json = Column(JSON, default=dict)
    is_active = Column(Boolean, default=True)
    last_verified_at = Column(DateTime, nullable=True)


class VideoPipeline(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "video_pipelines"

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    channel_id = Column(String(36), ForeignKey("channels.id"), nullable=True)
    is_enabled = Column(Boolean, default=True)

    # Schedule configuration
    schedule_type = Column(String(50), default="MANUAL")  # MANUAL, INTERVAL, CRON
    cron_expression = Column(String(100), nullable=True)  # e.g. "0 9 * * *"
    interval_minutes = Column(Integer, nullable=True)  # e.g. 1440
    last_run_at = Column(DateTime, nullable=True)
    next_run_at = Column(DateTime, nullable=True)

    # Pipeline flow configurations
    data_criteria = Column(JSON, default=dict)  # query, sources, max_items, recency_hours
    script_config = Column(JSON, default=dict)  # video_format, target_duration, language, tone, style_preset, voice_id, custom_instructions
    approval_mode = Column(String(50), default="HIL")  # HIL, AUTO_APPROVE
    publish_targets = Column(JSON, default=list)  # [{platform, connection_id, privacy_status}]

    runs = relationship("PipelineRun", back_populates="pipeline", order_by="PipelineRun.created_at.desc()", cascade="all, delete-orphan")


class PipelineRun(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "pipeline_runs"

    pipeline_id = Column(String(36), ForeignKey("video_pipelines.id"), nullable=False, index=True)
    trigger_type = Column(String(50), default="MANUAL")  # MANUAL, SCHEDULED
    status = Column(String(50), default="PENDING", index=True)  # PENDING, FETCHING_DATA, GENERATING_SCRIPT, GENERATING_VIDEO, AWAITING_APPROVAL, PUBLISHING, COMPLETED, REJECTED, FAILED

    fetched_items = Column(JSON, default=list)
    topic_summary = Column(Text, nullable=True)
    script_id = Column(String(36), ForeignKey("scripts.id"), nullable=True)
    video_project_id = Column(String(36), ForeignKey("video_projects.id"), nullable=True)

    generated_title = Column(String(500), nullable=True)
    generated_description = Column(Text, nullable=True)
    generated_hashtags = Column(JSON, default=list)

    publish_results = Column(JSON, default=list)  # [{platform, status, external_video_id, published_url, error}]
    logs = Column(JSON, default=list)  # [{timestamp, step, message}]
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    pipeline = relationship("VideoPipeline", back_populates="runs")
