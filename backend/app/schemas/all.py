from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

# --- Channel Schemas ---
class ChannelBase(BaseModel):
    name: str
    platform: str = "YouTube"
    niche: str = "Tech & AI"
    description: Optional[str] = None
    target_audience: str = "Creators, builders, and tech professionals"
    language: str = "en"
    tone: str = "Engaging, authoritative, energetic"
    branding_guidelines: Optional[str] = None
    content_pillars: List[str] = Field(default_factory=list)
    preferred_styles: List[str] = Field(default_factory=lambda: ["Cinematic", "3D Motion"])

class ChannelCreate(ChannelBase):
    pass

class ChannelResponse(ChannelBase):
    id: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

# --- Trend Schemas ---
class TrendMetricSnapshotSchema(BaseModel):
    view_count: int
    like_count: int
    comment_count: int
    snapshot_time: datetime
    model_config = ConfigDict(from_attributes=True)

class TrendAnalysisSchema(BaseModel):
    hook_analysis: Optional[str] = None
    content_structure: Optional[Dict[str, Any]] = None
    storytelling_technique: Optional[str] = None
    target_audience: Optional[str] = None
    emotional_triggers: Optional[List[str]] = None
    visual_style: Optional[str] = None
    narration_style: Optional[str] = None
    engagement_strategy: Optional[str] = None
    creation_potential_score: float = 8.5
    actionable_recommendations: Optional[List[str]] = None
    suggested_video_angles: Optional[List[str]] = None
    model_config = ConfigDict(from_attributes=True)

class TrendResponse(BaseModel):
    id: str
    external_id: Optional[str] = None
    platform: str
    format: str
    title: str
    channel_title: str
    channel_avatar_url: Optional[str] = None
    url: str
    thumbnail_url: Optional[str] = None
    duration: str
    duration_seconds: int
    published_at: datetime
    view_count: int
    like_count: int
    comment_count: int
    engagement_rate: float
    trend_score: float
    velocity_score: float
    region: str
    category: str
    language: str
    estimated_target_audience: str
    analysis: Optional[TrendAnalysisSchema] = None
    model_config = ConfigDict(from_attributes=True)

class TrendImportRequest(BaseModel):
    url: str
    platform: str = "YouTube"
    category: Optional[str] = "Tech & AI"
    region: Optional[str] = "US"

# --- Script Schemas ---
class ScriptSceneSchema(BaseModel):
    id: Optional[str] = None
    scene_number: int
    narration: Optional[str] = None
    dialogue: Optional[str] = None
    visual_description: Optional[str] = None
    environment: Optional[str] = None
    action: Optional[str] = None
    camera_movement: Optional[str] = None
    on_screen_text: Optional[str] = None
    sound_effects: Optional[str] = None
    background_music: Optional[str] = None
    transition: str = "Cut"
    estimated_duration_seconds: float = 5.0
    model_config = ConfigDict(from_attributes=True)

class ScriptGenerateRequest(BaseModel):
    trend_id: Optional[str] = None
    topic: Optional[str] = None
    custom_prompt: Optional[str] = None
    channel_id: Optional[str] = None
    target_platform: str = "YouTube"
    video_format: str = "Long-form"
    target_duration: str = "10 min"
    language: str = "en"
    tone: str = "Cinematic & Authoritative"
    storytelling_style: str = "Three-Act Narrative"
    hook_style: str = "Shocking Statistic / Bold Claim"
    call_to_action: str = "Subscribe and comment below"
    num_variations: int = 1
    custom_instructions: Optional[str] = None

class ScriptUpdate(BaseModel):
    title: Optional[str] = None
    opening_hook: Optional[str] = None
    introduction: Optional[str] = None
    main_content: Optional[str] = None
    ending: Optional[str] = None
    call_to_action: Optional[str] = None
    scenes: Optional[List[ScriptSceneSchema]] = None

class ScriptResponse(BaseModel):
    id: str
    channel_id: Optional[str] = None
    trend_id: Optional[str] = None
    title: str
    alternative_titles: List[str] = Field(default_factory=list)
    topic: Optional[str] = None
    target_platform: str
    video_format: str
    target_duration: str
    language: str
    tone: str
    opening_hook: Optional[str] = None
    introduction: Optional[str] = None
    main_content: Optional[str] = None
    ending: Optional[str] = None
    call_to_action: Optional[str] = None
    description: Optional[str] = None
    hashtags: List[str] = Field(default_factory=list)
    seo_keywords: List[str] = Field(default_factory=list)
    master_theme: Optional[Dict[str, Any]] = None
    status: str
    scenes: List[ScriptSceneSchema] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

# --- Video Lab Schemas ---
class PromptRefineRequest(BaseModel):
    prompt: str
    style_preset: str = "Cinematic"
    aspect_ratio: str = "16:9"
    mood: Optional[str] = "High-tech energetic"
    camera_movement: Optional[str] = "Slow push-in"

class PromptRefineResponse(BaseModel):
    original_prompt: str
    refined_prompt: str
    camera_movement: str
    lighting: str
    color_palette: str
    motion: str
    negative_prompt: str

class VideoSceneSchema(BaseModel):
    id: str
    scene_number: int
    narration: Optional[str] = None
    dialogue: Optional[str] = None
    visual_prompt: str
    refined_prompt: Optional[str] = None
    environment: Optional[str] = None
    action: Optional[str] = None
    camera_movement: Optional[str] = None
    reference_image_url: Optional[str] = None
    generated_video_url: Optional[str] = None
    audio_url: Optional[str] = None
    subtitle_text: Optional[str] = None
    transition: str = "Cut"
    duration_seconds: float = 5.0
    status: str
    model_config = ConfigDict(from_attributes=True)

class VideoProjectCreate(BaseModel):
    title: str
    workflow_type: str = "PROMPT_TO_VIDEO"  # SCRIPT_TO_VIDEO, PROMPT_TO_VIDEO
    script_id: Optional[str] = None
    channel_id: Optional[str] = None
    aspect_ratio: str = "16:9"
    resolution: str = "1080p"
    style_preset: str = "swiss-motion-graphics"
    language: Optional[str] = "en"
    voice_id: Optional[str] = None
    raw_prompt: Optional[str] = None
    refined_prompt: Optional[str] = None

class VideoProjectResponse(BaseModel):
    id: str
    script_id: Optional[str] = None
    title: str
    workflow_type: str
    aspect_ratio: str
    resolution: str
    style_preset: str
    master_theme: Optional[Dict[str, Any]] = None
    language: Optional[str] = "en"
    voice_id: Optional[str] = None
    fps: int
    status: str
    raw_prompt: Optional[str] = None
    refined_prompt: Optional[str] = None
    rendered_video_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    total_duration_seconds: float
    scenes: List[VideoSceneSchema] = Field(default_factory=list)
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

# --- Automation & Rules ---
class AutomationScheduleSchema(BaseModel):
    id: str
    name: str
    schedule_type: str
    cron_expression: Optional[str] = None
    interval_minutes: Optional[int] = None
    is_enabled: bool
    last_run_at: Optional[datetime] = None
    next_run_at: Optional[datetime] = None
    model_config = ConfigDict(from_attributes=True)

class AutomationRuleSchema(BaseModel):
    id: str
    name: str
    trigger_event: str
    condition_json: Dict[str, Any]
    action_json: Dict[str, Any]
    is_enabled: bool
    model_config = ConfigDict(from_attributes=True)
