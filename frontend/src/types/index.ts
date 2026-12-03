export interface Trend {
  id: string;
  external_id?: string;
  platform: string;
  format: string;
  title: string;
  channel_title: string;
  channel_avatar_url?: string;
  url: string;
  thumbnail_url?: string;
  duration: string;
  duration_seconds: number;
  published_at: string;
  view_count: number;
  like_count: number;
  comment_count: number;
  engagement_rate: number;
  trend_score: number;
  velocity_score: number;
  region: string;
  category: string;
  language: string;
  estimated_target_audience: string;
  analysis?: TrendAnalysis;
}

export interface TrendAnalysis {
  hook_analysis?: string;
  content_structure?: Record<string, string>;
  storytelling_technique?: string;
  target_audience?: string;
  emotional_triggers?: string[];
  visual_style?: string;
  narration_style?: string;
  engagement_strategy?: string;
  creation_potential_score: number;
  actionable_recommendations?: string[];
  suggested_video_angles?: string[];
}

export interface ScriptScene {
  id?: string;
  scene_number: number;
  narration?: string;
  dialogue?: string;
  visual_description?: string;
  environment?: string;
  action?: string;
  camera_movement?: string;
  on_screen_text?: string;
  sound_effects?: string;
  background_music?: string;
  transition: string;
  estimated_duration_seconds: number;
}

export interface Script {
  id: string;
  channel_id?: string;
  trend_id?: string;
  title: string;
  alternative_titles: string[];
  topic?: string;
  target_platform: string;
  video_format: string;
  target_duration: string;
  language: string;
  tone: string;
  opening_hook?: string;
  introduction?: string;
  main_content?: string;
  ending?: string;
  call_to_action?: string;
  description?: string;
  hashtags: string[];
  seo_keywords: string[];
  master_theme?: Record<string, string>;
  status: 'DRAFT' | 'APPROVED' | 'REJECTED' | 'CONVERTED_TO_VIDEO';
  scenes: ScriptScene[];
  created_at: string;
  updated_at: string;
}

export interface VideoScene {
  id: string;
  scene_number: number;
  narration?: string;
  dialogue?: string;
  visual_prompt: string;
  refined_prompt?: string;
  environment?: string;
  action?: string;
  camera_movement?: string;
  reference_image_url?: string;
  generated_video_url?: string;
  audio_url?: string;
  subtitle_text?: string;
  transition: string;
  duration_seconds: number;
  status: 'PENDING' | 'GENERATING' | 'COMPLETED' | 'FAILED';
}

export interface VideoStylePreview {
  bg: string;
  surface: string;
  border: string;
  text_primary: string;
  text_muted: string;
  accent: string;
  texture: string;
  is_dark: boolean;
  show_puppet: boolean;
  card_radius: string;
  card_border_w: string;
}

export interface VideoStyle {
  slug: string;
  num: string;
  name: string;
  category: string;
  description: string;
  uses: string[];
  duration_hint: number;
  preview_image_url?: string;
  demo_video_url?: string;
  preview?: VideoStylePreview;
}

export interface VoiceOption {
  id: string;
  name: string;
  language: string;
  gender: string;
}

export interface VideoProject {
  id: string;
  script_id?: string;
  title: string;
  workflow_type: 'SCRIPT_TO_VIDEO' | 'PROMPT_TO_VIDEO';
  aspect_ratio: string;
  resolution: string;
  style_preset: string;
  master_theme?: Record<string, string>;
  language?: string;
  voice_id?: string;
  fps: number;
  status: 'DRAFT' | 'GENERATING' | 'READY_FOR_REVIEW' | 'APPROVED' | 'COMPLETED';
  raw_prompt?: string;
  refined_prompt?: string;
  rendered_video_url?: string;
  thumbnail_url?: string;
  total_duration_seconds: number;
  scenes: VideoScene[];
  created_at: string;
}

export interface Channel {
  id: string;
  name: string;
  platform: string;
  niche: string;
  description?: string;
  target_audience: string;
  tone: string;
  content_pillars: string[];
  preferred_styles: string[];
}

export interface ModelInfo {
  id: string;
  display_name: string;
  description?: string;
  context_window?: number;
  provider: string;
  is_default: boolean;
}

export interface ProviderHealth {
  status: 'HEALTHY' | 'DEGRADED' | 'OFFLINE';
  latency_ms: number;
  message: string;
  provider_name: string;
  capabilities: string[];
  available_models?: string[];
}

export interface PromptProfile {
  id: string;
  prompt_key?: string;
  name: string;
  category: string;
  description?: string;
  template: string;
  default_template?: string;
  variables: string[];
  is_default: boolean;
  is_active?: boolean;
  is_customized?: boolean;
  version?: number;
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  notification_type: 'INFO' | 'SUCCESS' | 'WARNING' | 'ERROR' | string;
  is_read: boolean;
  metadata_json?: {
    pipeline_id?: string;
    run_id?: string;
    project_id?: string;
    target_path?: string;
  };
  created_at: string;
}

export interface AutomationSchedule {
  id: string;
  name: string;
  schedule_type: string;
  cron_expression?: string;
  interval_minutes?: number;
  is_enabled: boolean;
  last_run_at?: string;
  next_run_at?: string;
}

export interface AutomationRule {
  id: string;
  name: string;
  trigger_event: string;
  condition_json: Record<string, any>;
  action_json: Record<string, any>;
  is_enabled: boolean;
}

export interface PlatformConnection {
  id: string;
  platform: 'YouTube' | 'Instagram' | string;
  account_name: string;
  is_active: boolean;
  last_verified_at?: string;
  has_credentials: boolean;
}

export interface PublishTargetConfig {
  platform: 'YouTube' | 'Instagram' | string;
  connection_id?: string;
  privacy_status: string;
}

export interface VideoPipeline {
  id: string;
  name: string;
  description?: string;
  channel_id?: string;
  is_enabled: boolean;
  schedule_type: 'MANUAL' | 'INTERVAL' | 'CRON' | string;
  cron_expression?: string;
  interval_minutes?: number;
  last_run_at?: string;
  next_run_at?: string;
  data_criteria: {
    query?: string;
    sources?: string[];
    max_items?: number;
    recency_hours?: number;
  };
  script_config: {
    video_format?: string;
    target_duration?: string;
    language?: string;
    tone?: string;
    style_preset?: string;
    voice_id?: string;
    custom_instructions?: string;
  };
  approval_mode: 'HIL' | 'AUTO_APPROVE' | string;
  publish_targets: PublishTargetConfig[];
  latest_run_status?: string;
  created_at: string;
}

export interface PipelineRun {
  id: string;
  pipeline_id: string;
  pipeline_name: string;
  trigger_type: string;
  status: string;
  fetched_items: Array<{ source: string; title: string; url?: string; summary?: string }>;
  topic_summary?: string;
  script_id?: string;
  video_project_id?: string;
  rendered_video_url?: string;
  thumbnail_url?: string;
  duration_seconds: number;
  generated_title?: string;
  generated_description?: string;
  generated_hashtags: string[];
  publish_results: Array<{
    platform: string;
    status: string;
    external_video_id?: string;
    published_url?: string;
    error?: string;
    message?: string;
  }>;
  logs: Array<{ timestamp: string; step: string; message: string }>;
  error_message?: string;
  started_at?: string;
  completed_at?: string;
  created_at: string;
}
