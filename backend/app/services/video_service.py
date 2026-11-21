import asyncio
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.models.entities import VideoProject, VideoScene, Script, BackgroundJob
from app.schemas.all import VideoProjectCreate, PromptRefineRequest, PromptRefineResponse
from app.services.ai_gateway.router import ai_router
from app.services.media.processor import media_processor
from app.core.config import MEDIA_DIR

logger = logging.getLogger("creator_studio.video_service")

class VideoService:
    async def refine_prompt(self, req: PromptRefineRequest) -> PromptRefineResponse:
        system = (
            "You are a professional cinematic director and prompt engineer. "
            "Refine the given video prompt with specific camera movement, lighting, color palette, and motion parameters."
        )
        prompt = (
            f"Original user prompt: {req.prompt}\n"
            f"Style Preset: {req.style_preset}\n"
            f"Aspect Ratio: {req.aspect_ratio}\n"
            f"Mood: {req.mood}\n"
            f"Camera: {req.camera_movement}"
        )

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
                transition=sc.transition or "Cross Dissolve",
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

        # AI Director scene composition via Antigravity CLI / Active Gateway
        director_prompt = (
            f"You are an AI Video Director. Create 3 distinct scenes for an automated video with:\n"
            f"Concept: {project.title}\n"
            f"Refined Visual Prompt: {project.refined_prompt}\n"
            f"Style: {project.style_preset}\n"
            f"Aspect: {project.aspect_ratio}\n"
            f"Return JSON with an array 'scenes' containing 3 items: 'scene_number', 'narration', 'visual_prompt', 'subtitle_text', 'duration_seconds', 'transition'."
        )

        raw_scenes = []
        try:
            director_resp = await ai_router.route_llm(director_prompt, task="scene_decomposition")
            structured = director_resp.structured_data or {}
            raw_scenes = structured.get("scenes", [])
        except Exception as e:
            logger.warning(f"AI Director scene decomposition fallback: {e}")

        if not raw_scenes or len(raw_scenes) < 3:
            raw_scenes = [
                {
                    "scene_number": 1,
                    "narration": f"Here is the breakthrough reality behind {project.title}.",
                    "visual_prompt": f"Opening dynamic establishing shot. {project.refined_prompt}",
                    "subtitle_text": f"PART 1: {project.title[:30].upper()}",
                    "duration_seconds": 5.0,
                    "transition": "Cut"
                },
                {
                    "scene_number": 2,
                    "narration": f"Examining the core components, the shift becomes immediately apparent.",
                    "visual_prompt": f"Detailed core subject interaction with dramatic volumetric lighting. {project.refined_prompt}",
                    "subtitle_text": "SYSTEM ARCHITECTURE",
                    "duration_seconds": 5.0,
                    "transition": "Cross Dissolve"
                },
                {
                    "scene_number": 3,
                    "narration": f"The future of creator studios belongs to autonomous engineering. Subscribe for more.",
                    "visual_prompt": f"Cinematic closing perspective with high contrast moody studio lighting. {project.refined_prompt}",
                    "subtitle_text": "APEX CREATOR STUDIO",
                    "duration_seconds": 5.0,
                    "transition": "Fade to Black"
                }
            ]

        for sc_data in raw_scenes:
            vscene = VideoScene(
                video_project_id=project.id,
                scene_number=sc_data.get("scene_number", 1),
                narration=sc_data.get("narration"),
                visual_prompt=sc_data.get("visual_prompt", project.refined_prompt or project.title),
                refined_prompt=sc_data.get("visual_prompt", project.refined_prompt or project.title),
                subtitle_text=sc_data.get("subtitle_text", f"SCENE {sc_data.get('scene_number', 1)}"),
                transition=sc_data.get("transition", "Cross Dissolve"),
                duration_seconds=float(sc_data.get("duration_seconds", 5.0)),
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

        try:
            project = db.query(VideoProject).filter(VideoProject.id == scene.video_project_id).first()
            total_scenes = len(project.scenes) if (project and project.scenes) else 3
            aspect_ratio = project.aspect_ratio if project else "16:9"
            project_title = project.title if project else "Video Scene"

            # 1. Generate voiceover narration if text exists first to determine audio length
            audio_path = None
            if scene.narration:
                audio_resp = await ai_router.route_audio(scene.narration)
                scene.audio_url = audio_resp.audio_url
                audio_path = audio_resp.file_path
                scene.duration_seconds = audio_resp.duration_seconds
            else:
                scene.duration_seconds = max(3.0, scene.duration_seconds or 4.0)

            # 2. Render 2D animated puppet video clip with character, sets & kinetic typography
            from app.services.media.puppet_video_renderer import puppet_video_renderer
            try:
                rendered_clip_path, thumb_path = await puppet_video_renderer.render_scene_clip(
                    prompt=scene.visual_prompt,
                    scene_number=scene.scene_number,
                    total_scenes=total_scenes,
                    subtitle_text=scene.subtitle_text or (scene.narration[:85] if scene.narration else ""),
                    audio_path=audio_path,
                    duration=scene.duration_seconds,
                    aspect_ratio=aspect_ratio,
                    title=project_title
                )
                clip_filename = Path(rendered_clip_path).name
                thumb_filename = Path(thumb_path).name
                scene.reference_image_url = f"/storage/media/{thumb_filename}"
                scene.generated_video_url = f"/storage/media/{clip_filename}"
            except Exception as render_err:
                logger.warning(f"Puppet video renderer failed ({render_err}). Falling back to media processor fallback.")
                img_resp = await ai_router.route_image(
                    scene.visual_prompt,
                    options={
                        "scene_number": scene.scene_number,
                        "total_scenes": total_scenes,
                        "subtitle_text": scene.subtitle_text or (scene.narration[:70] if scene.narration else ""),
                        "aspect_ratio": aspect_ratio,
                        "style_preset": project.style_preset if project else "Educational Explainer"
                    }
                )
                scene.reference_image_url = img_resp.image_url
                rendered_clip_path = await media_processor.render_scene_clip(
                    image_path=img_resp.file_path,
                    audio_path=audio_path,
                    duration=scene.duration_seconds,
                    subtitle_text=scene.subtitle_text
                )
                clip_filename = Path(rendered_clip_path).name
                scene.generated_video_url = f"/storage/media/{clip_filename}"

            scene.status = "COMPLETED"
            db.commit()
            db.refresh(scene)
            return scene
        except Exception as e:
            logger.error(f"Error generating scene {scene_id}: {e}")
            scene.status = "FAILED"
            db.commit()
            raise

    async def render_final_video(self, project_id: str, db: Session) -> VideoProject:
        project = db.query(VideoProject).filter(VideoProject.id == project_id).first()
        if not project:
            raise ValueError(f"Project {project_id} not found")

        project.status = "GENERATING"
        db.commit()

        try:
            # Ensure all scenes are generated
            scene_clip_paths = []
            total_duration = 0.0

            for sc in project.scenes:
                if sc.status != "COMPLETED" or not sc.generated_video_url:
                    sc = await self.generate_scene_asset(sc.id, db)
                
                clip_name = sc.generated_video_url.split("/")[-1]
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
        except Exception as e:
            logger.error(f"Error rendering final video for project {project_id}: {e}")
            project.status = "DRAFT"
            db.commit()
            raise

video_service = VideoService()
