import asyncio
import logging
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.orm import Session

from app.core.config import EXPORTS_DIR, STORAGE_DIR
from app.core.database import SessionLocal
from app.models.entities import (
    Channel,
    NotificationRecord,
    PipelineRun,
    PlatformConnection,
    PublishingJob,
    VideoPipeline,
    VideoProject,
)
from app.schemas.all import ScriptGenerateRequest
from app.services.pipeline_data_fetcher import pipeline_data_fetcher
from app.services.platform_publisher import platform_publisher
from app.services.script_service import script_service
from app.services.video_service import video_service

logger = logging.getLogger("creator_studio.pipeline_service")


class PipelineService:
    def __init__(self) -> None:
        self.scheduler = AsyncIOScheduler()

    def start_scheduler(self) -> None:
        if not self.scheduler.running:
            self.scheduler.start()
        db = SessionLocal()
        try:
            pipelines = db.query(VideoPipeline).filter(VideoPipeline.is_enabled == True).all()
            for p in pipelines:
                self.sync_pipeline_schedule(p)
        finally:
            db.close()

    def shutdown_scheduler(self) -> None:
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)

    def sync_pipeline_schedule(self, pipeline: VideoPipeline) -> None:
        job_id = f"pipeline_{pipeline.id}"
        if self.scheduler.get_job(job_id):
            self.scheduler.remove_job(job_id)

        if not pipeline.is_enabled or pipeline.schedule_type == "MANUAL":
            pipeline.next_run_at = None
            return

        trigger = None
        if pipeline.schedule_type == "INTERVAL" and (pipeline.interval_minutes or 0) > 0:
            trigger = IntervalTrigger(minutes=int(pipeline.interval_minutes))
        elif pipeline.schedule_type == "CRON" and pipeline.cron_expression:
            parts = pipeline.cron_expression.strip().split()
            if len(parts) == 5:
                trigger = CronTrigger.from_crontab(pipeline.cron_expression.strip())

        if trigger:
            job = self.scheduler.add_job(
                self._scheduled_trigger,
                trigger=trigger,
                args=[pipeline.id],
                id=job_id,
                replace_existing=True,
            )
            next_fire = getattr(job, "next_run_time", None) or trigger.get_next_fire_time(None, datetime.now(timezone.utc))
            pipeline.next_run_at = next_fire.replace(tzinfo=None) if next_fire else None

    def remove_pipeline_schedule(self, pipeline_id: str) -> None:
        job_id = f"pipeline_{pipeline_id}"
        if self.scheduler.get_job(job_id):
            self.scheduler.remove_job(job_id)

    async def _scheduled_trigger(self, pipeline_id: str) -> None:
        self.start_pipeline_in_background(pipeline_id, trigger_type="SCHEDULED")

    def start_pipeline_in_background(
        self,
        pipeline_id: str,
        trigger_type: str = "MANUAL",
        existing_run_id: Optional[str] = None,
    ) -> None:
        """Runs pipeline execution on a dedicated daemon thread & event loop so the main API stays 100% responsive."""
        db = SessionLocal()
        try:
            pipeline = db.query(VideoPipeline).filter(VideoPipeline.id == pipeline_id).first()
            videos_per_run = int(((pipeline.script_config or {}) if pipeline else {}).get("videos_per_run") or 1)
        finally:
            db.close()

        def _worker() -> None:
            async def _run_batch() -> None:
                await self.execute_pipeline(pipeline_id, trigger_type, existing_run_id, batch_index=1)
                for idx in range(2, max(1, videos_per_run) + 1):
                    await self.execute_pipeline(pipeline_id, trigger_type, None, batch_index=idx)

            try:
                asyncio.run(_run_batch())
            except Exception as exc:
                logger.error(f"Background pipeline thread failed for {pipeline_id}: {exc}")

        threading.Thread(target=_worker, daemon=True, name=f"pipeline-{pipeline_id[:8]}").start()

    def _generate_viral_thumbnail(self, project: VideoProject, title_text: str) -> Optional[str]:
        """Generates a high-contrast viral thumbnail image (with Malayalam/Latin font support) from the best scene frame."""
        try:
            from PIL import Image, ImageDraw, ImageFont, ImageEnhance
            import textwrap

            is_short = (project.aspect_ratio or "16:9") == "9:16"
            width, height = (1080, 1920) if is_short else (1280, 720)

            base_img = None
            candidate_urls = [project.thumbnail_url] + [
                sc.reference_image_url for sc in (project.scenes or []) if sc.reference_image_url
            ]
            for url in candidate_urls:
                if not url:
                    continue
                rel = url.lstrip("/")
                if rel.startswith("storage/"):
                    rel = rel[len("storage/"):]
                fpath = STORAGE_DIR / rel
                if fpath.exists():
                    base_img = Image.open(fpath).convert("RGB").resize((width, height))
                    break

            if base_img is None:
                base_img = Image.new("RGB", (width, height), (18, 22, 34))

            # Darken slightly for punchy text contrast
            base_img = ImageEnhance.Brightness(base_img).enhance(0.68)
            overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)

            # Bottom gradient scrim
            scrim_top = int(height * 0.48)
            for y in range(scrim_top, height):
                alpha = int(215 * ((y - scrim_top) / max(1, height - scrim_top)))
                draw.line([(0, y), (width, y)], fill=(10, 10, 14, alpha))

            # Red accent bar
            bar_y = int(height * 0.58)
            draw.rectangle([(60, bar_y), (180, bar_y + 10)], fill=(255, 36, 36, 255))

            font = None
            font_size = 64 if is_short else 54
            for fp in [
                r"C:\Windows\Fonts\NirmalaB.ttf",
                r"C:\Windows\Fonts\Nirmala.ttf",
                r"C:\Windows\Fonts\arialbd.ttf",
                r"C:\Windows\Fonts\segoeui.ttf",
            ]:
                if Path(fp).exists():
                    try:
                        font = ImageFont.truetype(fp, font_size)
                        break
                    except Exception:
                        pass
            if font is None:
                font = ImageFont.load_default()

            clean_title = (title_text or project.title or "Viral Story").replace("Video:", "").strip()
            wrapped = textwrap.wrap(clean_title, width=20 if is_short else 26)[:3]
            text_y = bar_y + 28
            for line in wrapped:
                draw.text((64, text_y + 3), line, font=font, fill=(0, 0, 0, 230))
                draw.text((60, text_y), line, font=font, fill=(255, 255, 255, 255))
                text_y += font_size + 14

            composed = Image.alpha_composite(base_img.convert("RGBA"), overlay).convert("RGB")
            out_name = f"thumb_{project.id}.jpg"
            out_path = EXPORTS_DIR / out_name
            composed.save(out_path, "JPEG", quality=92)
            return f"/storage/exports/{out_name}"
        except Exception as e:
            logger.warning(f"Thumbnail generation fallback ({e})")
            return project.thumbnail_url

    def _append_log(self, run: PipelineRun, step: str, message: str, db: Session) -> None:
        logs = list(run.logs or [])
        logs.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "step": step,
            "message": message,
        })
        run.logs = logs
        db.commit()

    def create_run_record(self, pipeline_id: str, trigger_type: str, db: Session) -> PipelineRun:
        run = PipelineRun(
            pipeline_id=pipeline_id,
            trigger_type=trigger_type,
            status="PENDING",
            started_at=datetime.utcnow(),
            logs=[{
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "step": "QUEUED",
                "message": f"Pipeline run queued ({trigger_type}).",
            }],
        )
        db.add(run)
        db.commit()
        db.refresh(run)
        return run

    async def execute_pipeline(
        self,
        pipeline_id: str,
        trigger_type: str = "MANUAL",
        existing_run_id: Optional[str] = None,
        batch_index: int = 1,
    ) -> Optional[PipelineRun]:
        db = SessionLocal()
        try:
            pipeline = db.query(VideoPipeline).filter(VideoPipeline.id == pipeline_id).first()
            if not pipeline:
                logger.warning(f"Pipeline {pipeline_id} not found")
                return None

            if existing_run_id:
                run = db.query(PipelineRun).filter(PipelineRun.id == existing_run_id).first()
            else:
                run = self.create_run_record(pipeline_id, trigger_type, db)

            pipeline.last_run_at = datetime.utcnow()
            db.commit()

            # 1. Fetch live data based on criteria
            run.status = "FETCHING_DATA"
            self._append_log(run, "FETCHING_DATA", "Fetching live news, open-source tools, and trends...", db)

            recent_runs = (
                db.query(PipelineRun)
                .filter(PipelineRun.pipeline_id == pipeline_id, PipelineRun.id != run.id)
                .order_by(PipelineRun.created_at.desc())
                .limit(5)
                .all()
            )
            seen_titles = {
                item.get("title", "")
                for prev in recent_runs
                for item in (prev.fetched_items or [])
                if isinstance(item, dict)
            }

            criteria = pipeline.data_criteria or {}
            items = await pipeline_data_fetcher.fetch_items(criteria, exclude_titles=seen_titles)
            brief = pipeline_data_fetcher.build_topic_brief(criteria.get("query") or pipeline.name, items)
            run.fetched_items = items
            run.topic_summary = brief
            self._append_log(run, "FETCHING_DATA", f"Collected {len(items)} items for topic synthesis.", db)

            # 2. Script Generation
            run.status = "GENERATING_SCRIPT"
            self._append_log(run, "GENERATING_SCRIPT", "Generating script & scene choreography...", db)
            sc_cfg = pipeline.script_config or {}
            batch_note = f"\nBatch Variation #{batch_index}: Create a completely unique story/angle distinct from previous runs." if batch_index > 1 else ""
            custom_instr = (
                f"{sc_cfg.get('custom_instructions') or ''}{batch_note}\n\n"
                f"Use these live fetched items as inspiration/factual basis:\n{brief}"
            ).strip()

            script = await script_service.generate_script(
                ScriptGenerateRequest(
                    topic=criteria.get("query") or pipeline.name,
                    channel_id=pipeline.channel_id,
                    target_platform="YouTube",
                    video_format=sc_cfg.get("video_format") or "Shorts",
                    target_duration=sc_cfg.get("target_duration") or "60 sec",
                    language=sc_cfg.get("language") or "en",
                    tone=sc_cfg.get("tone") or "High-Energy Fast Paced",
                    custom_instructions=custom_instr,
                ),
                db,
            )
            run.script_id = script.id
            run.generated_title = script.title
            run.generated_description = script.description
            run.generated_hashtags = script.hashtags or []
            self._append_log(run, "GENERATING_SCRIPT", f"Script '{script.title}' generated ({len(script.scenes)} scenes).", db)

            # 3. Video & Scene Rendering
            run.status = "GENERATING_VIDEO"
            self._append_log(run, "GENERATING_VIDEO", "Creating video project & rendering scenes...", db)
            project = await video_service.create_project_from_script(
                script_id=script.id,
                db=db,
                style_preset=sc_cfg.get("style_preset") or "stick-explainer",
                voice_id=sc_cfg.get("voice_id") or None,
            )
            run.video_project_id = project.id
            db.commit()

            project = await video_service.render_final_video(project.id, db)
            self._append_log(
                run,
                "GENERATING_VIDEO",
                f"Master video rendered ({round(project.total_duration_seconds or 0, 1)}s): {project.rendered_video_url}",
                db,
            )

            # 3b. Thumbnail Generation Step
            run.status = "GENERATING_THUMBNAIL"
            self._append_log(run, "GENERATING_THUMBNAIL", "Generating high-CTR viral thumbnail...", db)
            thumb_url = self._generate_viral_thumbnail(project, run.generated_title or project.title)
            if thumb_url:
                project.thumbnail_url = thumb_url
                db.commit()
            self._append_log(run, "GENERATING_THUMBNAIL", f"Thumbnail ready: {project.thumbnail_url}", db)

            # 4. HIL Gate or Auto-Approve
            if (pipeline.approval_mode or "HIL").upper() == "HIL":
                run.status = "AWAITING_APPROVAL"
                self._append_log(
                    run,
                    "AWAITING_APPROVAL",
                    "Waiting for Human-in-the-Loop (HIL) confirmation before publishing.",
                    db,
                )
                db.add(NotificationRecord(
                    title=f"HIL Approval Needed: {pipeline.name}",
                    message=f"Video '{run.generated_title}' is ready for review and publishing.",
                    notification_type="WARNING",
                    metadata_json={"pipeline_id": pipeline.id, "run_id": run.id},
                ))
                db.commit()
                return db.query(PipelineRun).filter(PipelineRun.id == run.id).first()

            # Auto-approve path
            self._append_log(run, "AUTO_APPROVE", "Auto-Approve enabled — publishing to configured platforms...", db)
            return await self._publish_run_internal(run, pipeline, db)

        except Exception as e:
            logger.error(f"Pipeline execution error for {pipeline_id}: {e}")
            if "run" in locals() and run:
                run.status = "FAILED"
                run.error_message = str(e)
                run.completed_at = datetime.utcnow()
                self._append_log(run, "FAILED", f"Error: {e}", db)
            return None
        finally:
            db.close()

    async def approve_and_publish_run(
        self,
        run_id: str,
        db: Session,
        title: Optional[str] = None,
        description: Optional[str] = None,
        hashtags: Optional[List[str]] = None,
    ) -> PipelineRun:
        run = db.query(PipelineRun).filter(PipelineRun.id == run_id).first()
        if not run:
            raise ValueError("Pipeline run not found")
        pipeline = db.query(VideoPipeline).filter(VideoPipeline.id == run.pipeline_id).first()
        if not pipeline:
            raise ValueError("Pipeline not found")

        if title is not None:
            run.generated_title = title
        if description is not None:
            run.generated_description = description
        if hashtags is not None:
            run.generated_hashtags = hashtags
        db.commit()

        self._append_log(run, "HIL_APPROVED", "User approved video for publishing.", db)
        return await self._publish_run_internal(run, pipeline, db)

    async def _publish_run_internal(
        self,
        run: PipelineRun,
        pipeline: VideoPipeline,
        db: Session,
    ) -> PipelineRun:
        run.status = "PUBLISHING"
        db.commit()

        project = db.query(VideoProject).filter(VideoProject.id == run.video_project_id).first()
        if not project or not project.rendered_video_url:
            run.status = "FAILED"
            run.error_message = "No rendered video file found for publishing"
            run.completed_at = datetime.utcnow()
            db.commit()
            return run

        rel_path = project.rendered_video_url.lstrip("/")
        if rel_path.startswith("storage/"):
            rel_path = rel_path[len("storage/"):]
        video_file_path = STORAGE_DIR / rel_path
        if not video_file_path.exists():
            video_file_path = EXPORTS_DIR / Path(project.rendered_video_url).name

        targets = pipeline.publish_targets or [{"platform": "YouTube", "privacy_status": "private"}]
        results: List[Dict[str, Any]] = []
        resolved_channel_id = pipeline.channel_id or project.channel_id
        if not resolved_channel_id:
            first_ch = db.query(Channel).first()
            resolved_channel_id = first_ch.id if first_ch else None

        for target in targets:
            platform = target.get("platform", "YouTube")
            conn_id = target.get("connection_id")
            privacy = target.get("privacy_status") or "private"

            conn = None
            if conn_id:
                conn = db.query(PlatformConnection).filter(PlatformConnection.id == conn_id).first()
            if not conn:
                conn = (
                    db.query(PlatformConnection)
                    .filter(PlatformConnection.platform == platform, PlatformConnection.is_active == True)
                    .first()
                )

            creds = conn.credentials_json if conn else {}
            thumb_file_path = None
            if project.thumbnail_url:
                t_rel = project.thumbnail_url.lstrip("/")
                if t_rel.startswith("storage/"):
                    t_rel = t_rel[len("storage/"):]
                cand = STORAGE_DIR / t_rel
                if cand.exists():
                    thumb_file_path = cand

            res = await platform_publisher.publish(
                platform=platform,
                file_path=video_file_path,
                title=run.generated_title or project.title,
                description=run.generated_description or "",
                hashtags=run.generated_hashtags or [],
                privacy_status=privacy,
                credentials=creds,
                thumbnail_path=thumb_file_path,
            )
            results.append(res)

            if resolved_channel_id:
                db.add(PublishingJob(
                    channel_id=resolved_channel_id,
                    video_project_id=project.id,
                    platform=platform,
                    status=res.get("status", "PUBLISHED"),
                    published_at=datetime.utcnow() if res.get("status") == "PUBLISHED" else None,
                    external_video_id=res.get("external_video_id"),
                    metadata_json={
                        "title": run.generated_title,
                        "description": run.generated_description,
                        "hashtags": run.generated_hashtags,
                        "privacyStatus": privacy,
                        "published_url": res.get("published_url"),
                        "pipeline_run_id": run.id,
                    },
                    error_message=res.get("error") or res.get("message"),
                ))

        run.publish_results = results
        all_failed = all(r.get("status") == "FAILED" for r in results) if results else False
        run.status = "FAILED" if all_failed else "COMPLETED"
        run.completed_at = datetime.utcnow()
        self._append_log(run, "PUBLISHING", f"Publishing finished across {len(results)} platform(s).", db)
        db.commit()
        db.refresh(run)
        return run

    def reject_run(self, run_id: str, db: Session, reason: Optional[str] = None) -> PipelineRun:
        run = db.query(PipelineRun).filter(PipelineRun.id == run_id).first()
        if not run:
            raise ValueError("Pipeline run not found")
        run.status = "REJECTED"
        run.completed_at = datetime.utcnow()
        self._append_log(run, "REJECTED", reason or "Rejected during HIL review.", db)
        db.commit()
        db.refresh(run)
        return run


pipeline_service = PipelineService()
