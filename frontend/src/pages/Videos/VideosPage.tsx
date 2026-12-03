import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { VideoProject, Script } from '../../types';
import {
  Search, Trash2, Play, Download, Film, Video, Clock,
  Layers, RefreshCw, X, CheckCircle2, FolderOpen, ArrowLeft, FileText, ExternalLink
} from 'lucide-react';

export const VideosPage: React.FC = () => {
  const navigate = useNavigate();
  const [projects, setProjects] = useState<VideoProject[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<'ALL' | 'READY' | 'DRAFT' | 'ML' | 'EN'>('ALL');
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);
  const [previewProject, setPreviewProject] = useState<VideoProject | null>(null);
  const [scenesProject, setScenesProject] = useState<VideoProject | null>(null);
  const [linkedScript, setLinkedScript] = useState<Script | null>(null);
  const [loadingScript, setLoadingScript] = useState(false);

  const openScenesModal = async (proj: VideoProject) => {
    setScenesProject(proj);
    setLinkedScript(null);
    if (proj.script_id) {
      setLoadingScript(true);
      try {
        const sc = await api.getScriptById(proj.script_id);
        setLinkedScript(sc);
      } catch (e) {
        console.error(e);
      } finally {
        setLoadingScript(false);
      }
    }
  };

  const fetchVideos = async () => {
    setLoading(true);
    try {
      const data = await api.getVideoProjects();
      setProjects(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchVideos();
  }, []);

  useEffect(() => {
    if (!previewProject) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setPreviewProject(null);
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [previewProject]);

  const filteredProjects = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return projects.filter((p) => {
      const lang = (p.language || 'en').toLowerCase();
      const isReady = Boolean(p.rendered_video_url) || p.status === 'READY_FOR_REVIEW' || p.status === 'COMPLETED' || p.status === 'APPROVED';

      if (statusFilter === 'READY' && !isReady) return false;
      if (statusFilter === 'DRAFT' && isReady) return false;
      if (statusFilter === 'ML' && !lang.startsWith('ml')) return false;
      if (statusFilter === 'EN' && lang.startsWith('ml')) return false;

      if (!q) return true;
      return (
        p.title.toLowerCase().includes(q) ||
        (p.style_preset || '').toLowerCase().includes(q) ||
        (p.status || '').toLowerCase().includes(q) ||
        lang.includes(q)
      );
    });
  }, [projects, searchQuery, statusFilter]);

  const handleDelete = async (id: string) => {
    setDeletingId(id);
    try {
      await api.deleteVideoProject(id);
      setProjects((prev) => prev.filter((p) => p.id !== id));
      if (previewProject?.id === id) setPreviewProject(null);
      setConfirmDeleteId(null);
    } catch (e) {
      console.error(e);
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <h1 className="text-2xl font-bold tracking-tight text-white">Generated Videos</h1>
            <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30 uppercase">
              {projects.length} PROJECTS
            </span>
          </div>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Search, preview, download, edit, or delete your generated video projects and rendered MP4s.
          </p>
        </div>

        <button
          onClick={fetchVideos}
          className="yt-btn-secondary text-xs flex items-center space-x-1.5 self-start sm:self-auto"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          <span>Refresh Library</span>
        </button>
      </div>

      {/* Search & Filter Bar */}
      <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-4 flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-[#717171] absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search videos by title, style (e.g. blueprint, rubber-hose), or status..."
            className="w-full bg-[#121212] border border-[#383838] rounded-xl pl-9 pr-3 py-2 text-xs text-white placeholder-[#717171] focus:outline-none focus:border-[#FF0000]"
          />
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          {(
            [
              { key: 'ALL', label: 'All' },
              { key: 'READY', label: 'Rendered' },
              { key: 'DRAFT', label: 'Drafts' },
              { key: 'ML', label: 'Malayalam' },
              { key: 'EN', label: 'English' },
            ] as const
          ).map((tab) => (
            <button
              key={tab.key}
              onClick={() => setStatusFilter(tab.key)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                statusFilter === tab.key
                  ? 'bg-[#FF0000] text-white shadow'
                  : 'bg-[#272727] text-[#AAAAAA] hover:text-white'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Video Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {[1, 2, 3].map((n) => (
            <div key={n} className="bg-[#1F1F1F] border border-[#333333] rounded-2xl h-72 animate-pulse" />
          ))}
        </div>
      ) : filteredProjects.length === 0 ? (
        <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-12 text-center space-y-3">
          <FolderOpen className="w-10 h-10 text-[#555555] mx-auto" />
          <p className="text-sm font-semibold text-white">No generated videos found</p>
          <p className="text-xs text-[#AAAAAA]">
            {searchQuery
              ? 'Try clearing your search filter or switching tabs.'
              : 'Create a script or prompt in Video Generation Lab to render your first video.'}
          </p>
          <button
            onClick={() => navigate('/video-lab')}
            className="yt-btn-primary text-xs inline-flex items-center space-x-1.5 mt-2"
          >
            <Video className="w-3.5 h-3.5" />
            <span>Open Video Generation Lab</span>
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {filteredProjects.map((proj) => {
            const thumb =
              proj.thumbnail_url ||
              proj.scenes?.find((s) => s.reference_image_url)?.reference_image_url;
            const isRendered = Boolean(proj.rendered_video_url);
            const isConfirming = confirmDeleteId === proj.id;

            return (
              <div
                key={proj.id}
                className="bg-[#1F1F1F] border border-[#333333] hover:border-[#4A4A4A] rounded-2xl overflow-hidden flex flex-col transition-all"
              >
                {/* Thumbnail / Preview Area */}
                <div className="relative aspect-video bg-[#121212] overflow-hidden group">
                  {thumb ? (
                    <img
                      src={thumb}
                      alt={proj.title}
                      className="w-full h-full object-cover"
                    />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center text-[#555555]">
                      <Film className="w-10 h-10" />
                    </div>
                  )}

                  {/* Top Badges */}
                  <div className="absolute top-2.5 left-2.5 right-2.5 flex items-center justify-between">
                    <span
                      className={`text-[10px] font-bold px-2 py-0.5 rounded-full backdrop-blur ${
                        isRendered
                          ? 'bg-[#2BA640]/90 text-white'
                          : 'bg-black/75 text-[#CCCCCC] border border-white/15'
                      }`}
                    >
                      {isRendered ? 'READY' : proj.status}
                    </span>
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-black/75 text-[#3EA6FF] border border-white/15 uppercase">
                      {(proj.language || 'en').toUpperCase()} • {proj.aspect_ratio}
                    </span>
                  </div>

                  {/* Play Overlay */}
                  {isRendered && (
                    <button
                      onClick={() => setPreviewProject(proj)}
                      className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center"
                      title="Play Video"
                    >
                      <div className="w-12 h-12 rounded-full bg-[#FF0000] text-white flex items-center justify-center shadow-xl">
                        <Play className="w-5 h-5 ml-0.5" />
                      </div>
                    </button>
                  )}

                  {/* Duration Badge */}
                  {proj.total_duration_seconds > 0 && (
                    <span className="absolute bottom-2 right-2 text-[10px] font-mono font-bold px-1.5 py-0.5 rounded bg-black/80 text-white">
                      {proj.total_duration_seconds.toFixed(1)}s
                    </span>
                  )}
                </div>

                {/* Card Body */}
                <div className="p-4 flex-1 flex flex-col justify-between space-y-3">
                  <div className="space-y-1.5">
                    <h3 className="text-sm font-bold text-white line-clamp-2 leading-snug">
                      {proj.title}
                    </h3>
                    <div className="flex flex-wrap items-center gap-2 text-[11px] text-[#AAAAAA]">
                      <span className="px-2 py-0.5 rounded bg-[#272727] text-[#E0E0E0] font-medium">
                        {proj.style_preset}
                      </span>
                      <span className="flex items-center space-x-1">
                        <Layers className="w-3 h-3" />
                        <span>{proj.scenes?.length || 0} scenes</span>
                      </span>
                      <span className="flex items-center space-x-1">
                        <Clock className="w-3 h-3" />
                        <span>{new Date(proj.created_at).toLocaleDateString()}</span>
                      </span>
                    </div>
                  </div>

                  {/* Actions */}
                  {isConfirming ? (
                    <div className="bg-[#2A1515] border border-[#FF4E45]/40 rounded-xl p-2.5 flex items-center justify-between gap-2">
                      <span className="text-[11px] text-[#FF9999] font-medium">Delete permanently?</span>
                      <div className="flex items-center space-x-1.5">
                        <button
                          onClick={() => setConfirmDeleteId(null)}
                          className="px-2.5 py-1 rounded-lg bg-[#272727] text-xs text-white hover:bg-[#333333]"
                        >
                          Cancel
                        </button>
                        <button
                          onClick={() => handleDelete(proj.id)}
                          disabled={deletingId === proj.id}
                          className="px-2.5 py-1 rounded-lg bg-[#FF0000] text-xs text-white font-semibold hover:bg-red-700 disabled:opacity-50"
                        >
                          {deletingId === proj.id ? 'Deleting...' : 'Confirm'}
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div className="flex items-center justify-between pt-2 border-t border-[#2D2D2D] gap-2">
                      <div className="flex flex-wrap items-center gap-1.5">
                        {isRendered && (
                          <button
                            onClick={() => setPreviewProject(proj)}
                            className="px-2.5 py-1.5 rounded-lg bg-[#272727] hover:bg-[#333333] text-xs text-white flex items-center space-x-1"
                          >
                            <Play className="w-3 h-3 text-[#2BA640]" />
                            <span>Play</span>
                          </button>
                        )}
                        <button
                          onClick={() => openScenesModal(proj)}
                          className="px-2.5 py-1.5 rounded-lg bg-[#272727] hover:bg-[#333333] text-xs text-[#E0E0E0] flex items-center space-x-1"
                          title="View Script & Scenes"
                        >
                          <FileText className="w-3 h-3 text-amber-400" />
                          <span>Scenes</span>
                        </button>
                        {proj.script_id && (
                          <button
                            onClick={() => navigate(`/scripts?script_id=${proj.script_id}`)}
                            className="px-2.5 py-1.5 rounded-lg bg-[#272727] hover:bg-[#333333] text-xs text-[#FF8A8A] flex items-center space-x-1"
                            title="Open in Script Generation Lab"
                          >
                            <ExternalLink className="w-3 h-3" />
                            <span>Script Lab</span>
                          </button>
                        )}
                        <button
                          onClick={() => navigate(`/video-lab?project_id=${proj.id}`)}
                          className="px-2.5 py-1.5 rounded-lg bg-[#272727] hover:bg-[#333333] text-xs text-[#3EA6FF] flex items-center space-x-1"
                        >
                          <Video className="w-3 h-3" />
                          <span>Lab</span>
                        </button>
                        {isRendered && proj.rendered_video_url && (
                          <a
                            href={proj.rendered_video_url}
                            download
                            className="px-2.5 py-1.5 rounded-lg bg-[#272727] hover:bg-[#333333] text-xs text-[#AAAAAA] hover:text-white flex items-center"
                            title="Download MP4"
                          >
                            <Download className="w-3.5 h-3.5" />
                          </a>
                        )}
                      </div>

                      <button
                        onClick={() => setConfirmDeleteId(proj.id)}
                        className="px-2.5 py-1.5 rounded-lg bg-[#272727] hover:bg-[#FF0000]/20 text-xs text-[#AAAAAA] hover:text-[#FF4E45] flex items-center space-x-1 transition-colors"
                        title="Delete Video Project"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                        <span>Delete</span>
                      </button>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Script & Scenes Viewer Modal */}
      {scenesProject && (
        <div
          onClick={() => setScenesProject(null)}
          className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-4"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="bg-[#1F1F1F] border border-[#383838] rounded-2xl max-w-4xl w-full max-h-[88vh] flex flex-col overflow-hidden shadow-2xl"
          >
            <div className="flex items-center justify-between px-5 py-3.5 border-b border-[#2D2D2D] bg-[#161616] gap-3">
              <div className="flex items-center space-x-2.5 min-w-0">
                <FileText className="w-4 h-4 text-amber-400 shrink-0" />
                <h3 className="text-sm font-bold text-white truncate">
                  Script &amp; Scenes: {scenesProject.title}
                </h3>
              </div>
              <div className="flex items-center space-x-2 shrink-0">
                {scenesProject.script_id && (
                  <button
                    onClick={() => navigate(`/scripts?script_id=${scenesProject.script_id}`)}
                    className="yt-btn-primary text-xs flex items-center space-x-1.5"
                  >
                    <ExternalLink className="w-3.5 h-3.5" />
                    <span>Open in Script Generation Lab</span>
                  </button>
                )}
                <button
                  onClick={() => setScenesProject(null)}
                  className="p-1.5 rounded-lg bg-[#2A2A2A] hover:bg-[#3A3A3A] text-white"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>

            <div className="p-5 overflow-y-auto space-y-4">
              {loadingScript ? (
                <p className="text-xs text-[#AAAAAA]">Loading linked script details...</p>
              ) : linkedScript ? (
                <div className="bg-[#161616] border border-[#2D2D2D] rounded-xl p-4 space-y-2">
                  <div className="flex flex-wrap items-center gap-2 text-[11px]">
                    <span className="px-2 py-0.5 rounded bg-[#FF0000]/15 text-[#FF4E45] font-bold">
                      {linkedScript.tone || 'Default Tone'}
                    </span>
                    <span className="px-2 py-0.5 rounded bg-[#272727] text-[#CCCCCC]">
                      {linkedScript.video_format} • {linkedScript.target_duration}
                    </span>
                    <span className="px-2 py-0.5 rounded bg-[#272727] text-[#3EA6FF] uppercase">
                      {linkedScript.language || 'en'}
                    </span>
                  </div>
                  <h4 className="text-sm font-bold text-white">{linkedScript.title}</h4>
                  {linkedScript.opening_hook && (
                    <p className="text-xs text-[#CCCCCC]">
                      <strong className="text-amber-400">Opening Hook:</strong> {linkedScript.opening_hook}
                    </p>
                  )}
                </div>
              ) : null}

              <div className="space-y-2.5">
                <h4 className="text-xs font-bold uppercase tracking-wider text-[#AAAAAA]">
                  Scenes ({scenesProject.scenes?.length || 0})
                </h4>
                {(scenesProject.scenes || []).map((sc) => (
                  <div
                    key={sc.id}
                    className="bg-[#161616] border border-[#2D2D2D] rounded-xl p-4 space-y-2"
                  >
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-bold text-white">Scene {sc.scene_number}</span>
                      <div className="flex items-center gap-2 text-[11px]">
                        <span className="text-[#AAAAAA]">{sc.duration_seconds?.toFixed(1)}s</span>
                        <span className="px-2 py-0.5 rounded bg-[#272727] text-[#3EA6FF] font-semibold">
                          {sc.status}
                        </span>
                      </div>
                    </div>
                    {sc.narration && (
                      <p className="text-xs text-[#E8E8E8] leading-relaxed">
                        <strong className="text-[#AAAAAA]">Narration:</strong> {sc.narration}
                      </p>
                    )}
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px] text-[#AAAAAA]">
                      {sc.environment && (
                        <div>
                          <strong className="text-[#CCCCCC]">Environment:</strong> {sc.environment}
                        </div>
                      )}
                      {sc.action && (
                        <div>
                          <strong className="text-[#CCCCCC]">Action:</strong> {sc.action}
                        </div>
                      )}
                      {sc.camera_movement && (
                        <div>
                          <strong className="text-[#CCCCCC]">Camera:</strong> {sc.camera_movement}
                        </div>
                      )}
                      {sc.subtitle_text && (
                        <div>
                          <strong className="text-[#CCCCCC]">On-Screen Text:</strong> {sc.subtitle_text}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Video Player Modal */}
      {previewProject && previewProject.rendered_video_url && (
        <div
          onClick={() => setPreviewProject(null)}
          className="fixed inset-0 z-50 bg-black/85 backdrop-blur-sm flex items-center justify-center p-4"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="bg-[#1F1F1F] border border-[#383838] rounded-2xl max-w-4xl w-full overflow-hidden shadow-2xl"
          >
            <div className="flex items-center justify-between px-4 py-3 border-b border-[#2D2D2D] bg-[#161616] gap-3">
              <div className="flex items-center space-x-3 min-w-0">
                <button
                  onClick={() => setPreviewProject(null)}
                  className="px-3 py-1.5 rounded-lg bg-[#2A2A2A] hover:bg-[#3A3A3A] text-white text-xs font-semibold flex items-center space-x-1.5 shrink-0 border border-[#3F3F3F] transition-colors"
                >
                  <ArrowLeft className="w-4 h-4" />
                  <span>Back</span>
                </button>
                <CheckCircle2 className="w-4 h-4 text-[#2BA640] shrink-0" />
                <h3 className="text-sm font-bold text-white truncate">{previewProject.title}</h3>
              </div>
              <button
                onClick={() => setPreviewProject(null)}
                aria-label="Close video player"
                className="p-1.5 rounded-lg bg-[#FF0000]/85 hover:bg-[#FF0000] text-white shrink-0 transition-colors"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="bg-black aspect-video w-full">
              <video
                controls
                autoPlay
                src={previewProject.rendered_video_url}
                poster={previewProject.thumbnail_url || undefined}
                className="w-full h-full object-contain"
              />
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
