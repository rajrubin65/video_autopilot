import asyncio
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.models.entities import VideoProject, VideoScene, Script, BackgroundJob
from app.schemas.all import VideoProjectCreate, PromptRefineRequest, PromptRefineResponse
from app.services.ai_gateway.router import ai_router
from app.services.media.processor import media_processor

logger = logging.getLogger("creator_studio.video_service")

class VideoService:
    async def refine_prompt(self, req: PromptRefineRequest) -> PromptRefineResponse:
        system = "You are a professional cinematic director and prompt engineer. Refine the given video prompt with specific camera movement, lighting, color palette, and motion parameters."
        prompt = f"Original user prompt: {req.prompt}\nStyle Preset: {req.style_preset}\nAspect Ratio: {req.aspect_ratio}\nMood: {req.mood}\nCamera: {req.camera_movement}"

        resp = await ai_router.route_llm(prompt, system_prompt=system, task="prompt_refinement")
        data = resp.structured_data or {}

        return PromptRefineResponse(
            original_prompt=req.prompt,
            refined_prompt=data.get("refined_prompt", f"Cinematic 8k render of {req.prompt}, volumetric lighting, photorealistic studio"),
            camera_movement=data.get("camera_movement", req.camera_movement or "Smooth forward dolly"),
            lighting=data.get("lighting", "Volumetric key with subtle rim lighting"),
            color_palette=data.get("color_palette", "Obsidian and subtle crimson"),
            motion=data.get("motion", "Cinematic fluid camera motion"),
            negative_prompt=data.get("negative_prompt", "blurry, low quality, artifacts")
        )

    async def create_project_from_script(self, script_id: str, db: Session) -> VideoProject:
        script = db.query(Script).filter(Script.id == script_id).first()
        if not script:
            raise ValueError(f"Script {script_id} not found")

        project = VideoProject(
            channel_id=script.channel_id,
            script_id=script.id,
            title=f"Video: {script.title}",
            workflow_type="SCRIPT_TO_VIDEO",
            aspect_ratio="16:9" if script.video_format != "Shorts" else "9:16",
            resolution="1080p",
            style_preset="Cinematic",
            status="DRAFT"
        )
        db.add(project)
        db.flush()

        # Convert script scenes into video scenes
        for sc in script.scenes:
            vscene = VideoScene(
                video_project_id=project.id,
                scene_number=sc.scene_number,
                narration=sc.narration,
                dialogue=sc.dialogue,
                visual_prompt=sc.visual_description or f"Scene {sc.scene_number} illustration of {script.title}",
                refined_prompt=f"Cinematic photorealistic shot: {sc.visual_description}",
                subtitle_text=sc.on_screen_text or (sc.narration[:60] if sc.narration else ""),
                transition=sc.transition,
                duration_seconds=sc.estimated_duration_seconds or 5.0,
                status="PENDING"
            )
            db.add(vscene)

        script.status = "CONVERTED_TO_VIDEO"
        db.commit()
        return db.query(VideoProject).filter(VideoProject.id == project.id).first()

    async def create_prompt_to_video_project(self, req: VideoProjectCreate, db: Session) -> VideoProject:
        # Refine prompt if not already refined
        refined_data = None
        if not req.refined_prompt and req.raw_prompt:
            refined_data = await self.refine_prompt(PromptRefineRequest(
                prompt=req.raw_prompt,
                style_preset=req.style_preset,
                aspect_ratio=req.aspect_ratio
            ))

        project = VideoProject(
            channel_id=req.channel_id,
            title=req.title,
            workflow_type="PROMPT_TO_VIDEO",
            aspect_ratio=req.aspect_ratio,
            resolution=req.resolution,
            style_preset=req.style_preset,
            raw_prompt=req.raw_prompt,
            refined_prompt=refined_data.refined_prompt if refined_data else req.refined_prompt,
            status="DRAFT"
        )
        db.add(project)
        db.flush()

        # Seed 3 sequential scenes for prompt-to-video workflow
        scene_prompts = [
            f"Opening dynamic shot establishing {req.title}. {project.refined_prompt}",
            f"Detailed core subject interaction and action. {project.refined_prompt}",
            f"Cinematic closing perspective with dramatic lighting. {project.refined_prompt}"
        ]

        for idx, prompt_text in enumerate(scene_prompts, start=1):
            vscene = VideoScene(
                video_project_id=project.id,
                scene_number=idx,
                visual_prompt=prompt_text,
                refined_prompt=prompt_text,
                subtitle_text=f"SCENE {idx}: {req.title.upper()}",
                transition="Cut" if idx == 1 else "Cross Dissolve",
                duration_seconds=5.0,
                status="PENDING"
            )
            db.add(vscene)

        db.commit()
        return db.query(VideoProject).filter(VideoProject.id == project.id).first()

    async def generate_scene_asset(self, scene_id: str, db: Session) -> VideoScene:
        scene = db.query(VideoScene).filter(VideoScene.id == scene_id).first()
        if not scene:
            raise ValueError(f"Scene {scene_id} not found")

        scene.status = "GENERATING"
        db.commit()

        # 1. Generate image visual
        img_resp = await ai_router.route_image(scene.visual_prompt, options={"scene_number": scene.scene_number})
        scene.reference_image_url = img_resp.image_url

        # 2. Generate voiceover narration if text exists
        audio_path = None
        if scene.narration:
            audio_resp = await ai_router.route_audio(scene.narration)
            scene.audio_url = audio_resp.audio_url
            audio_path = audio_resp.file_path
            scene.duration_seconds = audio_resp.duration_seconds

        # 3. Render scene video clip using FFmpeg
        rendered_clip_path = await media_processor.render_scene_clip(
            image_path=img_resp.file_path,
            audio_path=audio_path,
            duration=scene.duration_seconds,
            subtitle_text=scene.subtitle_text
        )
        
        # Point generated_video_url to the clip
        clip_filename = Path(rendered_clip_path).name
        scene.generated_video_url = f"/storage/media/{clip_filename}"
        scene.status = "COMPLETED"
        
        db.commit()
        db.refresh(scene)
        return scene

    async def render_final_video(self, project_id: str, db: Session) -> VideoProject:
        project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
        if not project:
            raise ValueError(f"Project {project_id} not found")

        project.status = "GENERATING"
        db.commit()

        # Ensure all scenes are generated
        scene_clip_paths = []
        total_duration = 0.0

        for sc in project.scenes:
            if sc.status != "COMPLETED" or not sc.generated_video_url:
                sc = await self.generate_scene_asset(sc.id, db)
            
            clip_name = sc.generated_video_url.split("/")[-1]
            clip_full_path = media_processor.ffmpeg_path  # resolve storage
            from app.core.config import MEDIA_DIR
            clip_disk_path = str(MEDIA_DIR / clip_name)
            scene_clip_paths.append(clip_disk_path)
            total_duration += sc.duration_seconds

        # Concatenate and compose master video
        result = await media_processor.concatenate_scenes(scene_clip_paths, project.title)
        
        project.rendered_video_url = result["video_url"]
        project.thumbnail_url = result["thumbnail_url"]
        project.total_duration_seconds = total_duration
        project.status = "READY_FOR_REVIEW"

        db.commit()
        return db.query(VideoProject).filter(VideoProject.id == project.id).first()

video_service = VideoService()
