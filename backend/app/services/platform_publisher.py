import asyncio
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
import httpx

logger = logging.getLogger("creator_studio.platform_publisher")


class PlatformPublisher:
    """Publishes rendered MP4 videos to YouTube (Data API v3) and Instagram (Graph API Reels)."""

    async def test_connection(self, platform: str, credentials: Dict[str, Any]) -> Dict[str, Any]:
        plat = (platform or "").strip().lower()
        if plat == "youtube":
            try:
                token = await self._get_youtube_access_token(credentials)
                async with httpx.AsyncClient(timeout=15.0) as client:
                    resp = await client.get(
                        "https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                        headers={"Authorization": f"Bearer {token}"},
                    )
                    if resp.status_code != 200:
                        return {"ok": False, "error": f"YouTube API error ({resp.status_code}): {resp.text[:250]}"}
                    items = resp.json().get("items", [])
                    channel_name = items[0]["snippet"]["title"] if items else "Authenticated Channel"
                    return {"ok": True, "account_name": channel_name}
            except Exception as e:
                return {"ok": False, "error": str(e)}

        if plat == "instagram":
            ig_user_id = (credentials.get("ig_user_id") or "").strip()
            access_token = (credentials.get("access_token") or "").strip()
            if not ig_user_id or not access_token:
                return {"ok": False, "error": "Both IG User ID and Graph Access Token are required."}
            try:
                async with httpx.AsyncClient(timeout=15.0) as client:
                    resp = await client.get(
                        f"https://graph.facebook.com/v21.0/{ig_user_id}",
                        params={"fields": "id,username", "access_token": access_token},
                    )
                    if resp.status_code != 200:
                        return {"ok": False, "error": f"Instagram Graph error ({resp.status_code}): {resp.text[:250]}"}
                    data = resp.json()
                    return {"ok": True, "account_name": f"@{data.get('username') or ig_user_id}"}
            except Exception as e:
                return {"ok": False, "error": str(e)}

        return {"ok": False, "error": f"Unsupported platform: {platform}"}

    async def publish(
        self,
        platform: str,
        file_path: Path,
        title: str,
        description: str,
        hashtags: List[str],
        privacy_status: str,
        credentials: Dict[str, Any],
        thumbnail_path: Optional[Path] = None,
    ) -> Dict[str, Any]:
        plat = (platform or "").strip().lower()
        if not file_path.exists():
            return {
                "platform": platform,
                "status": "FAILED",
                "error": f"Rendered video file not found: {file_path}",
            }

        if plat == "youtube":
            return await self._publish_youtube(
                file_path, title, description, hashtags, privacy_status, credentials, thumbnail_path=thumbnail_path
            )
        if plat == "instagram":
            return await self._publish_instagram_reel(file_path, title, description, hashtags, credentials)

        return {"platform": platform, "status": "FAILED", "error": f"Unsupported platform: {platform}"}

    async def _get_youtube_access_token(self, credentials: Dict[str, Any]) -> str:
        client_id = (credentials.get("client_id") or "").strip()
        client_secret = (credentials.get("client_secret") or "").strip()
        refresh_token = (credentials.get("refresh_token") or "").strip()
        if not client_id or not client_secret or not refresh_token:
            raise ValueError("Missing YouTube OAuth credentials (client_id, client_secret, refresh_token)")

        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "refresh_token": refresh_token,
                    "grant_type": "refresh_token",
                },
            )
            if resp.status_code != 200:
                raise RuntimeError(f"YouTube OAuth refresh failed ({resp.status_code}): {resp.text[:250]}")
            token = resp.json().get("access_token")
            if not token:
                raise RuntimeError("YouTube OAuth response did not include access_token")
            return token

    async def _publish_youtube(
        self,
        file_path: Path,
        title: str,
        description: str,
        hashtags: List[str],
        privacy_status: str,
        credentials: Dict[str, Any],
        thumbnail_path: Optional[Path] = None,
    ) -> Dict[str, Any]:
        if not credentials or not credentials.get("refresh_token"):
            return {
                "platform": "YouTube",
                "status": "DRY_RUN",
                "external_video_id": None,
                "published_url": None,
                "message": "YouTube OAuth credentials not connected. Connect YouTube in Pipeline Connections to push live.",
            }

        try:
            token = await self._get_youtube_access_token(credentials)
            clean_tags = [t.lstrip("#") for t in (hashtags or []) if t][:15]
            full_desc = description or ""
            if hashtags:
                full_desc = f"{full_desc}\n\n{' '.join(hashtags)}".strip()

            metadata = {
                "snippet": {
                    "title": (title or "AI Generated Video")[:100],
                    "description": full_desc[:5000],
                    "tags": clean_tags,
                    "categoryId": "28",  # Science & Technology
                },
                "status": {
                    "privacyStatus": privacy_status or "private",
                    "selfDeclaredMadeForKids": False,
                },
            }

            file_bytes = file_path.read_bytes()
            async with httpx.AsyncClient(timeout=180.0) as client:
                init_resp = await client.post(
                    "https://www.googleapis.com/upload/youtube/v3/videos",
                    params={"uploadType": "resumable", "part": "snippet,status"},
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Content-Type": "application/json; charset=UTF-8",
                        "X-Upload-Content-Length": str(len(file_bytes)),
                        "X-Upload-Content-Type": "video/mp4",
                    },
                    json=metadata,
                )
                if init_resp.status_code not in (200, 201):
                    return {
                        "platform": "YouTube",
                        "status": "FAILED",
                        "error": f"YouTube upload init failed ({init_resp.status_code}): {init_resp.text[:300]}",
                    }

                upload_url = init_resp.headers.get("Location")
                if not upload_url:
                    return {"platform": "YouTube", "status": "FAILED", "error": "Missing YouTube resumable upload Location"}

                put_resp = await client.put(
                    upload_url,
                    headers={"Content-Type": "video/mp4"},
                    content=file_bytes,
                )
                if put_resp.status_code not in (200, 201):
                    return {
                        "platform": "YouTube",
                        "status": "FAILED",
                        "error": f"YouTube video upload failed ({put_resp.status_code}): {put_resp.text[:300]}",
                    }

                vid = put_resp.json().get("id")
                thumb_uploaded = False
                if vid and thumbnail_path and thumbnail_path.exists():
                    try:
                        thumb_resp = await client.post(
                            "https://www.googleapis.com/upload/youtube/v3/thumbnails/set",
                            params={"videoId": vid, "uploadType": "media"},
                            headers={
                                "Authorization": f"Bearer {token}",
                                "Content-Type": "image/jpeg",
                            },
                            content=thumbnail_path.read_bytes(),
                        )
                        thumb_uploaded = thumb_resp.status_code in (200, 201)
                    except Exception as thumb_err:
                        logger.warning(f"YouTube custom thumbnail upload notice: {thumb_err}")

                return {
                    "platform": "YouTube",
                    "status": "PUBLISHED",
                    "external_video_id": vid,
                    "published_url": f"https://www.youtube.com/watch?v={vid}" if vid else None,
                    "thumbnail_uploaded": thumb_uploaded,
                }
        except Exception as e:
            logger.error(f"YouTube publish error: {e}")
            return {"platform": "YouTube", "status": "FAILED", "error": str(e)}

    async def _publish_instagram_reel(
        self,
        file_path: Path,
        title: str,
        description: str,
        hashtags: List[str],
        credentials: Dict[str, Any],
    ) -> Dict[str, Any]:
        ig_user_id = (credentials.get("ig_user_id") or "").strip() if credentials else ""
        access_token = (credentials.get("access_token") or "").strip() if credentials else ""

        if not ig_user_id or not access_token:
            return {
                "platform": "Instagram",
                "status": "DRY_RUN",
                "external_video_id": None,
                "published_url": None,
                "message": "Instagram Graph API credentials not connected. Connect Instagram in Pipeline Connections to push live.",
            }

        try:
            caption = f"{title}\n\n{description or ''}".strip()
            if hashtags:
                caption = f"{caption}\n\n{' '.join(hashtags)}".strip()
            caption = caption[:2200]

            file_bytes = file_path.read_bytes()
            async with httpx.AsyncClient(timeout=180.0) as client:
                # 1. Create Resumable Reels Container
                container_resp = await client.post(
                    f"https://graph.facebook.com/v21.0/{ig_user_id}/media",
                    data={
                        "media_type": "REELS",
                        "upload_type": "resumable",
                        "caption": caption,
                        "access_token": access_token,
                    },
                )
                if container_resp.status_code != 200:
                    return {
                        "platform": "Instagram",
                        "status": "FAILED",
                        "error": f"Instagram container error ({container_resp.status_code}): {container_resp.text[:300]}",
                    }
                container_data = container_resp.json()
                creation_id = container_data.get("id")
                upload_uri = container_data.get("uri") or f"https://rupload.facebook.com/ig-api-upload/v21.0/{creation_id}"

                # 2. Upload MP4 bytes via Meta rupload
                up_resp = await client.post(
                    upload_uri,
                    headers={
                        "Authorization": f"OAuth {access_token}",
                        "offset": "0",
                        "file_size": str(len(file_bytes)),
                        "Content-Type": "application/octet-stream",
                    },
                    content=file_bytes,
                )
                if up_resp.status_code not in (200, 201):
                    return {
                        "platform": "Instagram",
                        "status": "FAILED",
                        "error": f"Instagram binary upload failed ({up_resp.status_code}): {up_resp.text[:300]}",
                    }

                # 3. Poll container status
                for _ in range(20):
                    status_resp = await client.get(
                        f"https://graph.facebook.com/v21.0/{creation_id}",
                        params={"fields": "status_code", "access_token": access_token},
                    )
                    status_code = status_resp.json().get("status_code") if status_resp.status_code == 200 else None
                    if status_code == "FINISHED":
                        break
                    if status_code == "ERROR":
                        return {"platform": "Instagram", "status": "FAILED", "error": "Instagram video processing failed"}
                    await asyncio.sleep(3)

                # 4. Publish Reel
                pub_resp = await client.post(
                    f"https://graph.facebook.com/v21.0/{ig_user_id}/media_publish",
                    data={"creation_id": creation_id, "access_token": access_token},
                )
                if pub_resp.status_code != 200:
                    return {
                        "platform": "Instagram",
                        "status": "FAILED",
                        "error": f"Instagram publish failed ({pub_resp.status_code}): {pub_resp.text[:300]}",
                    }
                media_id = pub_resp.json().get("id")
                return {
                    "platform": "Instagram",
                    "status": "PUBLISHED",
                    "external_video_id": media_id,
                    "published_url": f"https://www.instagram.com/reel/{media_id}/" if media_id else None,
                }
        except Exception as e:
            logger.error(f"Instagram publish error: {e}")
            return {"platform": "Instagram", "status": "FAILED", "error": str(e)}


platform_publisher = PlatformPublisher()
