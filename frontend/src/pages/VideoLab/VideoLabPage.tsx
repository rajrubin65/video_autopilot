import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { VideoProject, VideoScene } from '../../types';
import {
  Video, Sparkles, Film, Play, RefreshCw, CheckCircle2,
  Sliders, Camera, Sun, Layers, Download, ArrowRight, ExternalLink
} from 'lucide-react';

export const VideoLabPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const projectIdParam = searchParams.get('project_id');
  const navigate = useNavigate();

  const [projects, setProjects] = useState<VideoProject[]>([]);
  const [selectedProject, setSelectedProject] = useState<VideoProject | null>(null);
  
  // Prompt-to-Video State
  const [rawPrompt, setRawPrompt] = useState('Cyberpunk coder in dark studio directing autonomous AI video pipeline');
  const [refinedPrompt, setRefinedPrompt] = useState('');
  const [stylePreset, setStylePreset] = useState('Cinematic');
  const [aspectRatio, setAspectRatio] = useState('16:9');
  const [cameraMovement, setCameraMovement] = useState('Slow push-in with subtle tilt-up');
  
  const [refining, setRefining] = useState(false);
  const [creatingProject, setCreatingProject] = useState(false);
  const [rendering, setRendering] = useState(false);
  const [generatingSceneId, setGeneratingSceneId] = useState<string | null>(null);

  const stylePresets = [
    'Cinematic', 'Photorealistic', '3D Animation', '3D Cartoon',
    'Anime', 'Documentary', 'Motion Graphics', 'Minimalist'
  ];

  const aspectRatios = [
    { label: '16:9 (Landscape)', val: '16:9' },
    { label: '9:16 (Shorts/Reels)', val: '9:16' },
    { label: '1:1 (Square)', val: '1:1' }
  ];

  const fetchProjects = async () => {
    try {
      const data = await api.getVideoProjects();
      setProjects(data);
      if (data.length > 0) {
        if (projectIdParam) {
          const match = data.find((p) => p.id === projectIdParam);
          setSelectedProject(match || data[0]);
        } else if (!selectedProject) {
          setSelectedProject(data[0]);
        }
      }
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    fetchProjects();
  }, [projectIdParam]);

  const handleRefinePrompt = async () => {
    setRefining(true);
    try {
      const res = await api.refinePrompt({
        prompt: rawPrompt,
        style_preset: stylePreset,
        aspect_ratio: aspectRatio,
        camera_movement: cameraMovement,
      });
      setRefinedPrompt(res.refined_prompt);
    } catch (e) {
      console.error(e);
    } finally {
      setRefining(false);
    }
  };

  const handleCreatePromptProject = async () => {
    setCreatingProject(true);
    try {
      const proj = await api.createVideoProject({
        title: rawPrompt.slice(0, 40) + '...',
        workflow_type: 'PROMPT_TO_VIDEO',
        aspect_ratio: aspectRatio,
        style_preset: stylePreset,
        raw_prompt: rawPrompt,
        refined_prompt: refinedPrompt || rawPrompt,
      });
      setSelectedProject(proj);
      fetchProjects();
    } catch (e) {
      console.error(e);
    } finally {
      setCreatingProject(false);
    }
  };

  const handleGenerateScene = async (sceneId: string) => {
    setGeneratingSceneId(sceneId);
    try {
      await api.generateScene(sceneId);
      if (selectedProject) {
        const updated = await api.getVideoProjectById(selectedProject.id);
        setSelectedProject(updated);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setGeneratingSceneId(null);
    }
  };

  const handleRenderMasterVideo = async () => {
    if (!selectedProject) return;
    setRendering(true);
    try {
      const result = await api.renderProject(selectedProject.id);
      setSelectedProject(result);
      fetchProjects();
    } catch (e) {
      console.error(e);
    } finally {
      setRendering(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <h1 className="text-2xl font-bold tracking-tight text-white">Video Generation Lab</h1>
            <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30 uppercase">
              FFMPEG & AI DIRECTING
            </span>
          </div>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Refine cinematic camera prompts, synthesize high-resolution scene assets, and stitch full master videos with audio narration.
          </p>
        </div>

        {/* Existing Projects Dropdown */}
        {projects.length > 0 && (
          <div className="flex items-center space-x-2">
            <span className="text-xs text-[#AAAAAA]">Active Project:</span>
            <select
              value={selectedProject?.id || ''}
              onChange={(e) => {
                const match = projects.find((p) => p.id === e.target.value);
                if (match) setSelectedProject(match);
              }}
              className="bg-[#1F1F1F] border border-[#383838] text-white text-xs rounded-xl px-3 py-1.5 focus:outline-none focus:border-[#FF0000]"
            >
              {projects.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.title} ({p.status})
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {/* Workspace Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Prompt Refinement Assistant (5 Cols) */}
        <div className="lg:col-span-5 bg-[#1F1F1F] border border-[#333333] rounded-2xl p-5 space-y-5">
          <div className="flex items-center space-x-2 border-b border-[#2D2D2D] pb-3">
            <Sparkles className="w-4 h-4 text-[#FF0000]" />
            <h3 className="font-bold text-xs text-white uppercase tracking-wider">AI Prompt Refinement Assistant</h3>
          </div>

          <div className="space-y-4 text-xs">
            {/* Raw Prompt Input */}
            <div className="space-y-1">
              <label className="text-[#AAAAAA] font-medium">Concept Prompt</label>
              <textarea
                rows={3}
                value={rawPrompt}
                onChange={(e) => setRawPrompt(e.target.value)}
                placeholder="Describe your scene or video idea..."
                className="w-full bg-[#121212] border border-[#383838] rounded-xl p-2.5 text-xs text-white placeholder-[#717171] focus:outline-none focus:border-[#FF0000]"
              />
            </div>

            {/* Visual Style Preset */}
            <div className="space-y-1">
              <label className="text-[#AAAAAA] font-medium">Visual Style Preset</label>
              <select
                value={stylePreset}
                onChange={(e) => setStylePreset(e.target.value)}
                className="w-full bg-[#121212] border border-[#383838] rounded-xl px-3 py-2 text-xs text-white focus:outline-none focus:border-[#FF0000]"
              >
                {stylePresets.map((st) => (
                  <option key={st} value={st}>{st}</option>
                ))}
              </select>
            </div>

            {/* Aspect Ratio & Camera */}
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1">
                <label className="text-[#AAAAAA] font-medium">Aspect Ratio</label>
                <select
                  value={aspectRatio}
                  onChange={(e) => setAspectRatio(e.target.value)}
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl px-2.5 py-2 text-xs text-white focus:outline-none focus:border-[#FF0000]"
                >
                  {aspectRatios.map((ar) => (
                    <option key={ar.val} value={ar.val}>{ar.label}</option>
                  ))}
                </select>
              </div>

              <div className="space-y-1">
                <label className="text-[#AAAAAA] font-medium">Camera Dynamics</label>
                <input
                  type="text"
                  value={cameraMovement}
                  onChange={(e) => setCameraMovement(e.target.value)}
                  placeholder="e.g. Orbit 360"
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl px-2.5 py-2 text-xs text-white focus:outline-none focus:border-[#FF0000]"
                />
              </div>
            </div>

            {/* Refine Button */}
            <button
              onClick={handleRefinePrompt}
              disabled={refining}
              className="w-full yt-btn-secondary flex items-center justify-center space-x-1.5 py-2 text-xs"
            >
              {refining ? (
                <>
                  <div className="w-3.5 h-3.5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  <span>Consulting Director AI...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-3.5 h-3.5 text-[#3EA6FF]" />
                  <span>Refine Prompt Parameters</span>
                </>
              )}
            </button>

            {/* Refined Prompt Preview */}
            {refinedPrompt && (
              <div className="space-y-2 bg-[#151515] p-3.5 rounded-xl border border-[#2F2F2F]">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] uppercase font-bold text-[#3EA6FF]">Director Refined Prompt</span>
                  <span className="text-[10px] text-[#2BA640] font-medium">8K Ready</span>
                </div>
                <p className="text-xs text-[#E0E0E0] font-mono leading-relaxed">{refinedPrompt}</p>
                <div className="pt-2 flex justify-end">
                  <button
                    onClick={handleCreatePromptProject}
                    disabled={creatingProject}
                    className="yt-btn-primary text-xs flex items-center space-x-1.5 shadow"
                  >
                    <Video className="w-3.5 h-3.5" />
                    <span>Create Video Project</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Scene Manager & Composition Pipeline (7 Cols) */}
        <div className="lg:col-span-7 space-y-5">
          {selectedProject ? (
            <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-6 space-y-6">
              {/* Project Header */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#2D2D2D] pb-4">
                <div className="space-y-1">
                  <div className="flex items-center space-x-2">
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30">
                      {selectedProject.status}
                    </span>
                    <span className="text-xs text-[#AAAAAA]">{selectedProject.aspect_ratio} • {selectedProject.style_preset}</span>
                  </div>
                  <h2 className="text-lg font-bold text-white">{selectedProject.title}</h2>
                </div>

                {/* Master Render Button */}
                <button
                  onClick={handleRenderMasterVideo}
                  disabled={rendering}
                  className="yt-btn-primary text-xs flex items-center space-x-2 shadow-lg disabled:opacity-50"
                >
                  {rendering ? (
                    <>
                      <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                      <span>Composing FFmpeg Master...</span>
                    </>
                  ) : (
                    <>
                      <Film className="w-4 h-4" />
                      <span>Render Master Video</span>
                    </>
                  )}
                </button>
              </div>

              {/* Rendered Master Video Preview (if available) */}
              {selectedProject.rendered_video_url && (
                <div className="space-y-3 bg-[#151515] p-4 rounded-xl border border-[#FF0000]/40">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-[#2BA640] flex items-center space-x-1.5">
                      <CheckCircle2 className="w-4 h-4" />
                      <span>Rendered Master Video Ready</span>
                    </span>
                    <span className="text-xs text-[#AAAAAA] font-mono">
                      Duration: {selectedProject.total_duration_seconds.toFixed(1)}s
                    </span>
                  </div>

                  <div className="aspect-video w-full rounded-xl overflow-hidden bg-black shadow-2xl relative group">
                    <video
                      controls
                      src={selectedProject.rendered_video_url}
                      poster={selectedProject.thumbnail_url || undefined}
                      className="w-full h-full object-contain"
                    />
                  </div>

                  <div className="flex items-center justify-between pt-2">
                    <button
                      onClick={() => navigate(`/editor?project_id=${selectedProject.id}`)}
                      className="text-xs text-[#3EA6FF] hover:underline flex items-center space-x-1"
                    >
                      <Film className="w-3.5 h-3.5" />
                      <span>Open in Multi-Track Video Editor</span>
                    </button>

                    <a
                      href={selectedProject.rendered_video_url}
                      download
                      className="yt-btn-secondary text-xs flex items-center space-x-1"
                    >
                      <Download className="w-3.5 h-3.5" />
                      <span>Export Video File</span>
                    </a>
                  </div>
                </div>
              )}

              {/* Scene Manager Cards */}
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <h4 className="font-bold text-xs uppercase tracking-wider text-white">
                    Scene Sequence ({selectedProject.scenes?.length || 0} Scenes)
                  </h4>
                  <span className="text-[11px] text-[#717171]">Individual scene generation & audio sync</span>
                </div>

                <div className="space-y-3">
                  {selectedProject.scenes?.map((scene) => (
                    <div
                      key={scene.id}
                      className="bg-[#242424] p-4 rounded-xl border border-[#383838] flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4"
                    >
                      <div className="flex items-start space-x-3.5">
                        {/* Scene Media Preview Thumbnail */}
                        <div className="w-24 aspect-video rounded-lg overflow-hidden bg-black shrink-0 relative border border-[#383838]">
                          {scene.reference_image_url ? (
                            <img
                              src={scene.reference_image_url}
                              alt={`Scene ${scene.scene_number}`}
                              className="w-full h-full object-cover"
                            />
                          ) : (
                            <div className="w-full h-full flex items-center justify-center text-[10px] text-[#717171]">
                              Pending
                            </div>
                          )}
                          <span className="absolute bottom-0.5 right-0.5 bg-black/80 text-[9px] px-1 rounded text-white font-mono">
                            {scene.duration_seconds}s
                          </span>
                        </div>

                        <div className="space-y-1">
                          <div className="flex items-center space-x-2">
                            <span className="font-bold text-xs text-white">Scene {scene.scene_number}</span>
                            <span className={`text-[9px] font-bold px-1.5 py-0.2 rounded ${
                              scene.status === 'COMPLETED'
                                ? 'bg-[#2BA640]/20 text-[#2BA640]'
                                : 'bg-yellow-500/20 text-yellow-400'
                            }`}>
                              {scene.status}
                            </span>
                          </div>
                          <p className="text-xs text-[#E0E0E0] line-clamp-1">{scene.visual_prompt}</p>
                          {scene.narration && (
                            <p className="text-[11px] text-[#AAAAAA] line-clamp-1 italic">
                              "{scene.narration}"
                            </p>
                          )}
                        </div>
                      </div>

                      {/* Scene Action Button */}
                      <button
                        onClick={() => handleGenerateScene(scene.id)}
                        disabled={generatingSceneId === scene.id}
                        className="yt-btn-secondary text-xs flex items-center space-x-1.5 shrink-0"
                      >
                        {generatingSceneId === scene.id ? (
                          <>
                            <div className="w-3 h-3 border-2 border-white border-t-transparent rounded-full animate-spin" />
                            <span>Synthesizing...</span>
                          </>
                        ) : (
                          <>
                            <RefreshCw className="w-3.5 h-3.5" />
                            <span>{scene.status === 'COMPLETED' ? 'Regenerate' : 'Generate Asset'}</span>
                          </>
                        )}
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="bg-[#1F1F1F] rounded-2xl border border-[#333333] p-12 text-center space-y-3">
              <Film className="w-12 h-12 text-[#AAAAAA] mx-auto opacity-40" />
              <h3 className="font-semibold text-white text-sm">No Project Selected</h3>
              <p className="text-xs text-[#AAAAAA]">
                Transfer an approved script from the Script Lab or use the AI Prompt Refiner on the left to direct a new video.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
