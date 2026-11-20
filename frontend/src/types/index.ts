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
  reference_image_url?: string;
  generated_video_url?: string;
  audio_url?: string;
  subtitle_text?: string;
  transition: string;
  duration_seconds: number;
  status: 'PENDING' | 'GENERATING' | 'COMPLETED' | 'FAILED';
}

export interface VideoProject {
  id: string;
  title: string;
  workflow_type: 'SCRIPT_TO_VIDEO' | 'PROMPT_TO_VIDEO';
  aspect_ratio: string;
  resolution: string;
  style_preset: string;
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
  name: string;
  category: string;
  template: string;
  variables: string[];
  is_default: boolean;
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
