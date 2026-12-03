import React, { useState, useEffect, useMemo } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { VideoProject, VideoScene, VideoStyle, VoiceOption } from '../../types';
import {
  Video, Sparkles, Film, Play, RefreshCw, CheckCircle2,
  Sliders, Camera, Sun, Layers, Download, ArrowRight, ExternalLink, Volume2, Palette
} from 'lucide-react';

const getTextureStyle = (texture?: string): React.CSSProperties => {
  if (texture === 'blueprint-grid') {
    return {
      backgroundImage:
        'linear-gradient(rgba(56,189,248,0.16) 1px, transparent 1px), linear-gradient(90deg, rgba(56,189,248,0.16) 1px, transparent 1px)',
      backgroundSize: '16px 16px',
    };
  }
  if (texture === 'dot-grid' || texture === 'halftone') {
    return {
      backgroundImage: 'radial-gradient(rgba(148,163,184,0.35) 1px, transparent 1px)',
      backgroundSize: '10px 10px',
    };
  }
  if (texture === 'crt-scanlines') {
    return {
      backgroundImage:
        'repeating-linear-gradient(0deg, rgba(0,0,0,0.3) 0px, rgba(0,0,0,0.3) 1px, transparent 1px, transparent 3px)',
    };
  }
  return {
    backgroundImage:
      'linear-gradient(rgba(148,163,184,0.12) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,0.12) 1px, transparent 1px)',
    backgroundSize: '20px 20px',
  };
};

const StylePreviewCard: React.FC<{ styleObj: VideoStyle }> = ({ styleObj }) => {
  const pv = styleObj.preview;
  const [showDemoVideo, setShowDemoVideo] = useState(false);
  const [imgFailed, setImgFailed] = useState(false);

  useEffect(() => {
    setShowDemoVideo(false);
    setImgFailed(false);
  }, [styleObj.slug]);

  return (
    <div className="bg-[#151515] border border-[#2D2D2D] rounded-xl p-3 space-y-2.5">
      {/* Real Lemo-Opuscar 16:9 Style Preview (Still Image or Sample Film) */}
      <div className="relative w-full aspect-video rounded-lg overflow-hidden bg-black border border-[#333333] shadow-inner">
        {showDemoVideo && styleObj.demo_video_url ? (
          <video
            src={styleObj.demo_video_url}
            controls
            autoPlay
            loop
            muted
            playsInline
            className="w-full h-full object-cover"
          />
        ) : styleObj.preview_image_url && !imgFailed ? (
          <img
            src={styleObj.preview_image_url}
            alt={styleObj.name}
            onError={() => setImgFailed(true)}
            className="w-full h-full object-cover"
          />
        ) : pv ? (
          <div
            className="w-full h-full p-3 flex flex-col justify-between"
            style={{
              backgroundColor: pv.bg,
              color: pv.text_primary,
              ...getTextureStyle(pv.texture),
            }}
          >
            <div className="text-[9px] font-bold uppercase" style={{ color: pv.accent }}>
              {styleObj.name} ({styleObj.category})
            </div>
            <div className="text-xs font-black">{styleObj.description}</div>
          </div>
        ) : null}

        {styleObj.demo_video_url && (
          <button
            type="button"
            onClick={() => setShowDemoVideo((prev) => !prev)}
            className="absolute bottom-2 right-2 px-2.5 py-1 rounded-full bg-black/80 hover:bg-[#FF0000] text-white text-[10px] font-bold flex items-center space-x-1 border border-white/20 transition-colors"
          >
            <Play className="w-3 h-3" />
            <span>{showDemoVideo ? 'Show Still' : 'Play Style Sample'}</span>
          </button>
        )}
      </div>

      {/* Style Description & Uses */}
      <div className="space-y-1.5">
        <div className="flex items-center justify-between">
          <span className="text-[11px] font-bold text-white">
            #{styleObj.num} {styleObj.name}
          </span>
          <span className="text-[10px] px-2 py-0.5 rounded bg-[#272727] text-[#3EA6FF] font-medium">
            {styleObj.category}
          </span>
        </div>
        <p className="text-[11px] text-[#BBBBBB] leading-relaxed">
          {styleObj.description}
        </p>
        {styleObj.uses && styleObj.uses.length > 0 && (
          <div className="flex flex-wrap gap-1 pt-0.5">
            {styleObj.uses.map((u) => (
              <span
                key={u}
                className="text-[9px] px-1.5 py-0.5 rounded bg-[#222222] text-[#999999] border border-[#333333]"
              >
                {u}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export const VideoLabPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const projectIdParam = searchParams.get('project_id');
  const navigate = useNavigate();

  const [projects, setProjects] = useState<VideoProject[]>([]);
  const [selectedProject, setSelectedProject] = useState<VideoProject | null>(null);
  
  // Prompt-to-Video State
  const [rawPrompt, setRawPrompt] = useState('Cyberpunk coder in dark studio directing autonomous AI video pipeline');
  const [refinedPrompt, setRefinedPrompt] = useState('');
  const [stylePreset, setStylePreset] = useState('stick-explainer');
  const [language, setLanguage] = useState('en');
  const [voiceId, setVoiceId] = useState('en-US-ChristopherNeural');
  const [aspectRatio, setAspectRatio] = useState('16:9');
  const [cameraMovement, setCameraMovement] = useState('Slow push-in with subtle tilt-up');

  const [videoStyles, setVideoStyles] = useState<VideoStyle[]>([]);
  const [voices, setVoices] = useState<VoiceOption[]>([]);
  
  const [refining, setRefining] = useState(false);
  const [creatingProject, setCreatingProject] = useState(false);
  const [rendering, setRendering] = useState(false);
  const [generatingSceneId, setGeneratingSceneId] = useState<string | null>(null);

  const selectedStyleObj = useMemo(() => {
    return (
      videoStyles.find(
        (s) => s.slug === stylePreset || s.name.toLowerCase() === stylePreset.toLowerCase()
      ) || videoStyles[0]
    );
  }, [videoStyles, stylePreset]);

  const activeProjectStyleObj = useMemo(() => {
    if (!selectedProject) return selectedStyleObj;
    return (
      videoStyles.find(
        (s) =>
          s.slug === selectedProject.style_preset ||
          s.name.toLowerCase() === (selectedProject.style_preset || '').toLowerCase()
      ) || selectedStyleObj
    );
  }, [videoStyles, selectedProject, selectedStyleObj]);

  const aspectRatios = [
    { label: '16:9 (Landscape)', val: '16:9' },
    { label: '9:16 (Shorts/Reels)', val: '9:16' },
    { label: '1:1 (Square)', val: '1:1' }
  ];

  const fetchProjects = async () => {
    try {
      const data = await api.getVideoProjects();
      setProjects(data);
      if (projectIdParam) {
        const match = data.find((p) => p.id === projectIdParam);
        if (match) {
          setSelectedProject(match);
        } else {
          try {
            const direct = await api.getVideoProjectById(projectIdParam);
            setSelectedProject(direct);
            setProjects((prev) => [direct, ...prev.filter((p) => p.id !== direct.id)]);
          } catch (err) {
            console.error(err);
            if (data.length > 0) setSelectedProject(data[0]);
          }
        }
      } else if (data.length > 0 && !selectedProject) {
        setSelectedProject(data[0]);
      }
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    if (!selectedProject) return;
    setStylePreset(selectedProject.style_preset || 'swiss-motion-graphics');
    setAspectRatio(selectedProject.aspect_ratio || '16:9');
    const projLang = selectedProject.language || 'en';
    setLanguage(projLang);
    setVoiceId(
      selectedProject.voice_id ||
        (projLang === 'ml' ? 'ml-IN-MidhunNeural' : 'en-US-ChristopherNeural')
    );
    if (selectedProject.workflow_type === 'SCRIPT_TO_VIDEO') {
      const sceneSummary = (selectedProject.scenes || [])
        .map((s) => `Scene ${s.scene_number}: ${s.narration || s.visual_prompt}`)
        .join('\n');
      setRawPrompt(`${selectedProject.title}\n\n${sceneSummary}`.trim());
      setRefinedPrompt('');
    } else {
      setRawPrompt(selectedProject.raw_prompt || selectedProject.title);
      setRefinedPrompt(selectedProject.refined_prompt || '');
    }
  }, [selectedProject?.id]);

  // Poll live scene progress while rendering master video
  useEffect(() => {
    if (!rendering && selectedProject?.status !== 'GENERATING') return;
    if (!selectedProject?.id) return;
    const interval = setInterval(async () => {
      try {
        const fresh = await api.getVideoProjectById(selectedProject.id);
        setSelectedProject(fresh);
      } catch {
        // ignore transient poll errors
      }
    }, 1200);
    return () => clearInterval(interval);
  }, [rendering, selectedProject?.id, selectedProject?.status]);

  useEffect(() => {
    fetchProjects();
    api.getVideoStyles().then(setVideoStyles).catch(console.error);
    api.getVideoVoices().then(setVoices).catch(console.error);
  }, [projectIdParam]);

  const handleLanguageChange = (newLang: string) => {
    setLanguage(newLang);
    const matchingVoice = voices.find((v) => v.language === newLang);
    if (matchingVoice) {
      setVoiceId(matchingVoice.id);
    } else if (newLang === 'ml') {
      setVoiceId('ml-IN-MidhunNeural');
    } else {
      setVoiceId('en-US-ChristopherNeural');
    }
  };

  const handleUpdateActiveProject = async (patch: { style_preset?: string; language?: string; voice_id?: string; aspect_ratio?: string }) => {
    if (!selectedProject) return;
    if (patch.style_preset !== undefined) setStylePreset(patch.style_preset);
    if (patch.language !== undefined) setLanguage(patch.language);
    if (patch.voice_id !== undefined) setVoiceId(patch.voice_id);
    if (patch.aspect_ratio !== undefined) setAspectRatio(patch.aspect_ratio);
    try {
      const updated = await api.updateVideoProject(selectedProject.id, patch);
      setSelectedProject(updated);
      setProjects((prev) => prev.map((p) => (p.id === updated.id ? updated : p)));
    } catch (e) {
      console.error(e);
    }
  };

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
        language: language,
        voice_id: voiceId,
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
          <div className="flex items-center justify-between border-b border-[#2D2D2D] pb-3">
            <div className="flex items-center space-x-2">
              <Sparkles className="w-4 h-4 text-[#FF0000]" />
              <h3 className="font-bold text-xs text-white uppercase tracking-wider">
                {selectedProject?.workflow_type === 'SCRIPT_TO_VIDEO'
                  ? 'Loaded Script & Style Config'
                  : 'AI Prompt Refinement Assistant'}
              </h3>
            </div>
            {selectedProject?.workflow_type === 'SCRIPT_TO_VIDEO' && (
              <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#2BA640]/20 text-[#2BA640] border border-[#2BA640]/30">
                SCRIPT LOADED ({selectedProject.scenes?.length || 0} SCENES)
              </span>
            )}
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

            {/* Top 5 Claude YouTube Video Styles */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <label className="text-[#AAAAAA] font-medium flex items-center space-x-1.5">
                  <Palette className="w-3.5 h-3.5 text-[#FF4E45]" />
                  <span>Video Style (Top 5 Claude YouTube Styles)</span>
                </label>
                <span className="text-[10px] text-[#3EA6FF] font-semibold">
                  {videoStyles.length} styles
                </span>
              </div>

              <select
                value={stylePreset}
                onChange={(e) => {
                  const val = e.target.value;
                  setStylePreset(val);
                  if (selectedProject) {
                    handleUpdateActiveProject({ style_preset: val });
                  }
                }}
                className="w-full bg-[#121212] border border-[#383838] rounded-xl px-3 py-2 text-xs text-white focus:outline-none focus:border-[#FF0000]"
              >
                {videoStyles.map((st) => (
                  <option key={st.slug} value={st.slug}>
                    {st.name} — {st.category}
                  </option>
                ))}
              </select>

              {selectedStyleObj && <StylePreviewCard styleObj={selectedStyleObj} />}
            </div>

            {/* Audio Language & Edge-TTS Voice */}
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1">
                <label className="text-[#AAAAAA] font-medium flex items-center space-x-1">
                  <Volume2 className="w-3 h-3 text-[#3EA6FF]" />
                  <span>Audio Language</span>
                </label>
                <select
                  value={language}
                  onChange={(e) => {
                    const nl = e.target.value;
                    handleLanguageChange(nl);
                    if (selectedProject) {
                      const nv = nl === 'ml' ? 'ml-IN-MidhunNeural' : 'en-US-ChristopherNeural';
                      handleUpdateActiveProject({ language: nl, voice_id: nv });
                    }
                  }}
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl px-2.5 py-2 text-xs text-white focus:outline-none focus:border-[#FF0000]"
                >
                  <option value="en">English (en-US/IN)</option>
                  <option value="ml">Malayalam (മലയാളം)</option>
                </select>
              </div>

              <div className="space-y-1">
                <label className="text-[#AAAAAA] font-medium">Edge-TTS Voice</label>
                <select
                  value={voiceId}
                  onChange={(e) => {
                    const val = e.target.value;
                    setVoiceId(val);
                    if (selectedProject) {
                      handleUpdateActiveProject({ voice_id: val });
                    }
                  }}
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl px-2.5 py-2 text-xs text-white focus:outline-none focus:border-[#FF0000]"
                >
                  {(voices.filter((v) => v.language === language).length > 0
                    ? voices.filter((v) => v.language === language)
                    : voices
                  ).map((v) => (
                    <option key={v.id} value={v.id}>{v.name}</option>
                  ))}
                </select>
              </div>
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
                    <span className="text-xs text-[#AAAAAA]">
                      {selectedProject.aspect_ratio} • {activeProjectStyleObj?.name || selectedProject.style_preset} • {(selectedProject.language || 'en').toUpperCase()}
                    </span>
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

              {/* Active Project Style & Audio Language Controls */}
              <div className="bg-[#151515] border border-[#2D2D2D] rounded-xl p-3.5 space-y-2.5 text-xs">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5">
                  <div className="space-y-1">
                    <label className="text-[10px] text-[#AAAAAA] uppercase font-bold">Project Video Style</label>
                    <select
                      value={selectedProject.style_preset || 'swiss-motion-graphics'}
                      onChange={(e) => handleUpdateActiveProject({ style_preset: e.target.value })}
                      className="w-full bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-1.5 text-xs text-white focus:outline-none focus:border-[#FF0000]"
                    >
                      {videoStyles.map((st) => (
                        <option key={st.slug} value={st.slug}>
                          #{st.num} {st.name}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="space-y-1">
                    <label className="text-[10px] text-[#AAAAAA] uppercase font-bold">Audio Language</label>
                    <select
                      value={selectedProject.language || 'en'}
                      onChange={(e) => {
                        const nl = e.target.value;
                        const defaultV = nl === 'ml' ? 'ml-IN-MidhunNeural' : 'en-US-ChristopherNeural';
                        handleUpdateActiveProject({ language: nl, voice_id: defaultV });
                      }}
                      className="w-full bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-1.5 text-xs text-white focus:outline-none focus:border-[#FF0000]"
                    >
                      <option value="en">English</option>
                      <option value="ml">Malayalam (മലയാളം)</option>
                    </select>
                  </div>

                  <div className="space-y-1">
                    <label className="text-[10px] text-[#AAAAAA] uppercase font-bold">Edge-TTS Voice</label>
                    <select
                      value={selectedProject.voice_id || (selectedProject.language === 'ml' ? 'ml-IN-MidhunNeural' : 'en-US-ChristopherNeural')}
                      onChange={(e) => handleUpdateActiveProject({ voice_id: e.target.value })}
                      className="w-full bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-1.5 text-xs text-white focus:outline-none focus:border-[#FF0000]"
                    >
                      {voices
                        .filter((v) => v.language === (selectedProject.language || 'en'))
                        .map((v) => (
                          <option key={v.id} value={v.id}>{v.name}</option>
                        ))}
                    </select>
                  </div>
                </div>
                {activeProjectStyleObj && (
                  <p className="text-[11px] text-[#AAAAAA]">
                    <span className="text-[#3EA6FF] font-semibold">{activeProjectStyleObj.category}:</span>{' '}
                    {activeProjectStyleObj.description}
                  </p>
                )}
              </div>

              {/* Live Video Generation Progress Bar */}
              {(rendering || selectedProject.status === 'GENERATING') && (() => {
                const total = selectedProject.scenes?.length || 0;
                const completed = (selectedProject.scenes || []).filter((s) => s.status === 'COMPLETED').length;
                const activeScene = (selectedProject.scenes || []).find((s) => s.status === 'GENERATING');
                const pct = total > 0 ? Math.round((completed / total) * 100) : 0;
                return (
                  <div className="bg-[#151515] border border-[#FF0000]/40 rounded-xl p-4 space-y-2.5">
                    <div className="flex items-center justify-between text-xs">
                      <div className="flex items-center space-x-2">
                        <div className="w-3.5 h-3.5 border-2 border-[#FF4E45] border-t-transparent rounded-full animate-spin" />
                        <span className="font-bold text-white">
                          {activeScene
                            ? `Rendering Scene ${activeScene.scene_number} of ${total}...`
                            : completed >= total && total > 0
                            ? 'Stitching Final Master MP4 with FFmpeg...'
                            : 'Initializing Scene Render Pipeline...'}
                        </span>
                      </div>
                      <span className="font-mono font-bold text-[#3EA6FF]">
                        {completed} / {total} Scenes ({pct}%)
                      </span>
                    </div>
                    <div className="w-full h-2.5 bg-[#272727] rounded-full overflow-hidden">
                      <div
                        className="h-full bg-gradient-to-r from-[#FF0000] to-[#FF4E45] transition-all duration-500 ease-out"
                        style={{ width: `${Math.max(4, pct)}%` }}
                      />
                    </div>
                  </div>
                );
              })()}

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
