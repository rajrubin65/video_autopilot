# Database Schema Documentation

The system models 24 entities representing the complete creator content lifecycle.

### Core Entities
1. **User**: Authentication, superuser status, creator identity.
2. **Channel**: Platform profiles, niches, target audiences, brand voice guidelines, visual styles.
3. **TrendSource**: Ingestion sources (YouTube API, Instagram API, URL Import, Mock).
4. **Trend**: External video metadata, view counts, velocity per hour, calculated trend score, format (Shorts/Long-form).
5. **TrendMetricSnapshot**: Time-series log of views, likes, and comments for growth curve analysis.
6. **TrendAnalysis**: AI strategy reports (Hook breakdown, 3-act content structure, emotional triggers, creator angles).
7. **ContentIdea**: Saved concepts inspired by trends.
8. **PromptProfile**: Reusable prompt templates with variable interpolation.
9. **PromptVersion**: Change history for prompt templates.
10. **Script**: Multi-act video scripts with titles, opening hooks, and SEO tags.
11. **ScriptVersion**: Snapshot history of script modifications.
12. **ScriptScene**: Decomposed scene units (narration, dialogue, visual description, text overlay, SFX, BGM, transition).
13. **VideoProject**: Directing workspace (16:9, 9:16, 1:1, style presets, master render URL).
14. **VideoScene**: Scene instances with reference image URL, synthesized audio URL, rendered clip URL, and status.
15. **GeneratedAsset**: File registry for images, audio, and video files.
16. **Character**: Persistent AI character profiles with style seeds.
17. **VoiceProfile**: Synthetic TTS profiles with accent and cadence settings.
18. **AIProviderConfig**: Configured provider gateways (CLI, API, Mock).
19. **AIModelConfig**: Registered model capabilities and task mappings.
20. **BackgroundJob**: Persistent job queue with status (`PENDING`, `RUNNING`, `COMPLETED`, `FAILED`).
21. **AutomationSchedule**: APScheduler cron and interval configurations.
22. **AutomationRule**: IF-THEN event reaction rules.
23. **NotificationRecord**: In-app notifications and alerts.
24. **PublishingJob**: Scheduled release queue with human-in-the-loop approval.
25. **AnalyticsSnapshot**: Performance tracking on published videos.
