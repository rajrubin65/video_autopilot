# API Documentation (v1)

Base URL: `/api/v1`

### 1. Trend Intelligence (`/trends`)
- `GET /trends`: Retrieve trending videos with filters (`category`, `platform`, `format`, `region`, `date_preset`, `sort_by`).
- `GET /trends/{trend_id}`: Retrieve single trend metadata and snapshots.
- `POST /trends/{trend_id}/analyze`: Trigger AI trend analysis report.
- `POST /trends/import-url`: Import a manual YouTube video URL.

### 2. Script Generation Lab (`/scripts`)
- `GET /scripts`: List scripts.
- `GET /scripts/{script_id}`: Retrieve script with scene decomposition.
- `POST /scripts/generate`: Generate structured multi-scene script.
- `PUT /scripts/{script_id}`: Inline edit script title, scenes, and notes.
- `POST /scripts/{script_id}/approve`: Mark script as approved.

### 3. Video Generation Lab (`/video-lab`)
- `GET /video-lab/projects`: List video projects.
- `GET /video-lab/projects/{project_id}`: Retrieve project details and scenes.
- `POST /video-lab/projects`: Create project.
- `POST /video-lab/projects/from-script/{script_id}`: Convert approved script into video project preserving scene structure.
- `POST /video-lab/refine-prompt`: AI Prompt Refinement Assistant.
- `POST /video-lab/scenes/{scene_id}/generate`: Generate single scene visual, audio, and FFmpeg clip.
- `POST /video-lab/projects/{project_id}/render`: Render final master video using FFmpeg.

### 4. Channels (`/channels`)
- `GET /channels`: List channels.
- `POST /channels`: Create new channel profile.

### 5. AI Provider Gateway (`/providers`)
- `GET /providers/health`: Check health of all registered providers.
- `POST /providers/test-connectivity/{key}`: Test connectivity to a specific provider adapter.

### 6. Scheduler (`/scheduler`)
- `GET /scheduler/schedules`: List APScheduler cron tasks.
- `GET /scheduler/rules`: List IF-THEN automation rules.
- `GET /scheduler/notifications`: List studio notifications.
