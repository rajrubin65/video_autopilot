import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { Script, ScriptScene, Trend } from '../../types';
import { useStudioStore } from '../../store/useStudioStore';
import {
  FileText, Sparkles, Check, ArrowRight, Play, Copy,
  Edit3, Trash2, Clock, Video, ListPlus, Send, CheckCircle2
} from 'lucide-react';

export const ScriptsPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const trendId = searchParams.get('trend_id');
  const navigate = useNavigate();
  const { currentChannel } = useStudioStore();

  const [scripts, setScripts] = useState<Script[]>([]);
  const [selectedScript, setSelectedScript] = useState<Script | null>(null);
  const [sourceTrend, setSourceTrend] = useState<Trend | null>(null);
  
  // Generation Form State
  const [topic, setTopic] = useState('');
  const [targetPlatform, setTargetPlatform] = useState('YouTube');
  const [videoFormat, setVideoFormat] = useState('Long-form');
  const [targetDuration, setTargetDuration] = useState('10 min');
  const [tone, setTone] = useState('Cinematic & Authoritative');
  const [customInstructions, setCustomInstructions] = useState('');
  const [generating, setGenerating] = useState(false);
  const [activeTab, setActiveTab] = useState<'editor' | 'library'>('editor');

  const fetchScripts = async () => {
    try {
      const data = await api.getScripts();
      setScripts(data);
      if (trendId) {
        const matchingScript = data.find(s => s.trend_id === trendId);
        if (matchingScript) {
          setSelectedScript(matchingScript);
        } else {
          setSelectedScript(null);
        }
      } else if (data.length > 0 && !selectedScript) {
        setSelectedScript(data[0]);
      }
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    fetchScripts();
    if (trendId) {
      setSelectedScript(null);
      api.getTrendById(trendId).then((trend) => {
        setSourceTrend(trend);
        setTopic(trend.title);
        setVideoFormat(trend.format);
        setCustomInstructions(
          `Inspired by viral trend "${trend.title}" by ${trend.channel_title}. Focus on psychological retention, modern storytelling, and dynamic pacing.`
        );
      }).catch(console.error);
    }
  }, [trendId]);

  const handleGenerateScript = async (e: React.FormEvent) => {
    e.preventDefault();
    setGenerating(true);
    try {
      const newScript = await api.generateScript({
        trend_id: trendId || undefined,
        topic: topic || 'The Autonomous AI Video Revolution',
        channel_id: currentChannel?.id,
        target_platform: targetPlatform,
        video_format: videoFormat,
        target_duration: targetDuration,
        tone: tone,
        custom_instructions: customInstructions,
      });
      setSelectedScript(newScript);
      fetchScripts();
      setActiveTab('editor');
    } catch (e) {
      console.error(e);
    } finally {
      setGenerating(false);
    }
  };

  const handleApprove = async () => {
    if (!selectedScript) return;
    try {
      const updated = await api.approveScript(selectedScript.id);
      setSelectedScript(updated);
      fetchScripts();
    } catch (e) {
      console.error(e);
    }
  };

  const handleTransferToVideoLab = async () => {
    if (!selectedScript) return;
    try {
      const project = await api.createProjectFromScript(selectedScript.id);
      navigate(`/video-lab?project_id=${project.id}`);
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <h1 className="text-2xl font-bold tracking-tight text-white">Script Generation Lab</h1>
            <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30 uppercase">
              MULTI-SCENE ENGINE
            </span>
          </div>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Transform trending concepts into structured multi-scene video scripts with precise narration, visual prompts, and audio cues.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          <button
            onClick={() => setActiveTab('editor')}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
              activeTab === 'editor' ? 'bg-[#FF0000] text-white shadow' : 'bg-[#272727] text-[#AAAAAA]'
            }`}
          >
            Studio Editor
          </button>
          <button
            onClick={() => setActiveTab('library')}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
              activeTab === 'library' ? 'bg-[#FF0000] text-white shadow' : 'bg-[#272727] text-[#AAAAAA]'
            }`}
          >
            Script Library ({scripts.length})
          </button>
        </div>
      </div>

      {/* Main Workspace Split */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Script Configuration & Generator (4 Cols) */}
        <div className="lg:col-span-4 bg-[#1F1F1F] border border-[#333333] rounded-2xl p-5 space-y-5">
          <div className="flex items-center space-x-2 border-b border-[#2D2D2D] pb-3">
            <Sparkles className="w-4 h-4 text-[#FF0000]" />
            <h3 className="font-bold text-xs text-white uppercase tracking-wider">Script Configuration</h3>
          </div>

          {sourceTrend && (
            <div className="bg-[#272727] p-3 rounded-xl border border-[#FF0000]/30 space-y-1">
              <span className="text-[10px] uppercase font-bold text-[#FF4E45]">Originating Trend</span>
              <p className="text-xs font-medium text-white line-clamp-1">{sourceTrend.title}</p>
              <p className="text-[10px] text-[#AAAAAA]">{sourceTrend.channel_title} • {sourceTrend.category}</p>
            </div>
          )}

          <form onSubmit={handleGenerateScript} className="space-y-4 text-xs">
            {/* Topic Input */}
            <div className="space-y-1">
              <label className="text-[#AAAAAA] font-medium">Core Video Topic</label>
              <input
                type="text"
                required
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                placeholder="e.g. How Autonomous AI Swarms Are Replacing Video Editors"
                className="w-full bg-[#121212] border border-[#383838] rounded-xl px-3 py-2 text-xs text-white placeholder-[#717171] focus:outline-none focus:border-[#FF0000]"
              />
            </div>

            {/* Platform & Format */}
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1">
                <label className="text-[#AAAAAA] font-medium">Platform</label>
                <select
                  value={targetPlatform}
                  onChange={(e) => setTargetPlatform(e.target.value)}
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl px-2.5 py-2 text-xs text-white focus:outline-none focus:border-[#FF0000]"
                >
                  <option value="YouTube">YouTube</option>
                  <option value="Instagram">Instagram</option>
                </select>
              </div>

              <div className="space-y-1">
                <label className="text-[#AAAAAA] font-medium">Format</label>
                <select
                  value={videoFormat}
                  onChange={(e) => setVideoFormat(e.target.value)}
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl px-2.5 py-2 text-xs text-white focus:outline-none focus:border-[#FF0000]"
                >
                  <option value="Long-form">Long-form (16:9)</option>
                  <option value="Shorts">Shorts / Reels (9:16)</option>
                </select>
              </div>
            </div>

            {/* Duration & Tone */}
            <div className="grid grid-cols-2 gap-3">
              <div className="space-y-1">
                <label className="text-[#AAAAAA] font-medium">Target Duration</label>
                <select
                  value={targetDuration}
                  onChange={(e) => setTargetDuration(e.target.value)}
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl px-2.5 py-2 text-xs text-white focus:outline-none focus:border-[#FF0000]"
                >
                  <option value="60 sec">60 Seconds</option>
                  <option value="5 min">5 Minutes</option>
                  <option value="10 min">10 Minutes</option>
                  <option value="15 min">15 Minutes</option>
                </select>
              </div>

              <div className="space-y-1">
                <label className="text-[#AAAAAA] font-medium">Tone & Style</label>
                <select
                  value={tone}
                  onChange={(e) => setTone(e.target.value)}
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl px-2.5 py-2 text-xs text-white focus:outline-none focus:border-[#FF0000]"
                >
                  <option value="Cinematic & Authoritative">Cinematic & Authoritative</option>
                  <option value="High-Energy Fast Paced">High-Energy Fast Paced</option>
                  <option value="Documentary Explainer">Documentary Explainer</option>
                  <option value="Technical Deep-Dive">Technical Deep-Dive</option>
                </select>
              </div>
            </div>

            {/* Custom Instructions */}
            <div className="space-y-1">
              <label className="text-[#AAAAAA] font-medium">Channel Brand Context & Constraints</label>
              <textarea
                rows={3}
                value={customInstructions}
                onChange={(e) => setCustomInstructions(e.target.value)}
                placeholder="Specific camera angles, technical keywords, or recurring segment phrases..."
                className="w-full bg-[#121212] border border-[#383838] rounded-xl p-2.5 text-xs text-white placeholder-[#717171] focus:outline-none focus:border-[#FF0000]"
              />
            </div>

            <button
              type="submit"
              disabled={generating}
              className="w-full yt-btn-primary flex items-center justify-center space-x-2 py-2.5 shadow-lg disabled:opacity-50"
            >
              {generating ? (
                <>
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  <span>Synthesizing Scene Blueprint...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4" />
                  <span>Generate Full Script</span>
                </>
              )}
            </button>
          </form>
        </div>

        {/* Right Column: Active Script Workspace (8 Cols) */}
        <div className="lg:col-span-8 space-y-4">
          {selectedScript ? (
            <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-6 space-y-6">
              {/* Script Title & Action Header */}
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#2D2D2D] pb-4">
                <div className="space-y-1">
                  <div className="flex items-center space-x-2">
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded ${
                      selectedScript.status === 'APPROVED'
                        ? 'bg-[#2BA640]/20 text-[#2BA640] border border-[#2BA640]/30'
                        : 'bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30'
                    }`}>
                      {selectedScript.status}
                    </span>
                    <span className="text-xs text-[#AAAAAA]">{selectedScript.target_platform} • {selectedScript.video_format}</span>
                  </div>
                  <h2 className="text-lg font-bold text-white leading-snug">{selectedScript.title}</h2>
                </div>

                <div className="flex items-center space-x-2 shrink-0">
                  {selectedScript.status !== 'APPROVED' && (
                    <button
                      onClick={handleApprove}
                      className="yt-btn-secondary text-xs flex items-center space-x-1.5"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5 text-[#2BA640]" />
                      <span>Approve Script</span>
                    </button>
                  )}

                  <button
                    onClick={handleTransferToVideoLab}
                    className="yt-btn-primary text-xs flex items-center space-x-1.5 shadow-md"
                  >
                    <Video className="w-3.5 h-3.5" />
                    <span>Transfer to Video Lab</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>

              {/* Hook & Intro Block */}
              <div className="space-y-3">
                <div className="bg-[#151515] p-4 rounded-xl border border-[#2B2B2B] space-y-1.5">
                  <span className="text-[10px] uppercase font-bold text-[#3EA6FF] tracking-wider">Cold Open Hook (0:00 - 0:15)</span>
                  <p className="text-xs text-[#E0E0E0] leading-relaxed italic font-serif">
                    "{selectedScript.opening_hook}"
                  </p>
                </div>

                <div className="bg-[#151515] p-4 rounded-xl border border-[#2B2B2B] space-y-1.5">
                  <span className="text-[10px] uppercase font-bold text-[#AAAAAA] tracking-wider">Introduction & Thesis</span>
                  <p className="text-xs text-[#D0D0D0] leading-relaxed">
                    {selectedScript.introduction}
                  </p>
                </div>
              </div>

              {/* Scene Breakdown */}
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <h4 className="font-bold text-xs uppercase tracking-wider text-white">
                    Scene Breakdown ({selectedScript.scenes?.length || 0} Scenes)
                  </h4>
                  <span className="text-[11px] text-[#717171]">Est. Duration: {selectedScript.target_duration}</span>
                </div>

                <div className="space-y-3">
                  {selectedScript.scenes?.map((scene) => (
                    <div
                      key={scene.scene_number}
                      className="bg-[#242424] p-4 rounded-xl border border-[#383838] space-y-3 hover:border-[#4F4F4F] transition-all"
                    >
                      <div className="flex items-center justify-between text-xs border-b border-[#303030] pb-2">
                        <div className="flex items-center space-x-2">
                          <span className="w-5 h-5 rounded-full bg-[#FF0000] text-white flex items-center justify-center font-bold text-[10px]">
                            {scene.scene_number}
                          </span>
                          <span className="font-bold text-white">Scene {scene.scene_number}</span>
                          <span className="text-[#AAAAAA]">({scene.estimated_duration_seconds}s)</span>
                        </div>
                        <span className="text-[11px] text-[#717171] font-mono">{scene.transition}</span>
                      </div>

                      {/* Narration */}
                      <div className="space-y-1">
                        <span className="text-[10px] uppercase font-bold text-[#3EA6FF]">Narration</span>
                        <p className="text-xs text-[#F1F1F1] leading-relaxed">{scene.narration}</p>
                      </div>

                      {/* Visual Direction */}
                      <div className="space-y-1 bg-[#1A1A1A] p-2.5 rounded-lg border border-[#2F2F2F]">
                        <span className="text-[10px] uppercase font-bold text-[#2BA640]">Visual Prompt / Direction</span>
                        <p className="text-xs text-[#AAAAAA] font-mono leading-relaxed">{scene.visual_description}</p>
                      </div>

                      {/* On Screen Text & SFX */}
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-[11px] text-[#AAAAAA]">
                        <div><strong className="text-white">Text Overlay:</strong> {scene.on_screen_text || 'None'}</div>
                        <div><strong className="text-white">SFX & Music:</strong> {scene.sound_effects || scene.background_music || 'Atmospheric'}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Call to Action & SEO */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
                <div className="bg-[#151515] p-3.5 rounded-xl border border-[#2B2B2B] space-y-1">
                  <span className="text-[10px] uppercase font-bold text-[#FF4E45]">Ending CTA</span>
                  <p className="text-xs text-[#E0E0E0]">{selectedScript.call_to_action}</p>
                </div>

                <div className="bg-[#151515] p-3.5 rounded-xl border border-[#2B2B2B] space-y-1">
                  <span className="text-[10px] uppercase font-bold text-[#3EA6FF]">SEO Hashtags</span>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {selectedScript.hashtags?.map((tag, idx) => (
                      <span key={idx} className="text-[10px] text-[#3EA6FF] bg-[#3EA6FF]/10 px-2 py-0.5 rounded font-mono">
                        {tag}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          ) : sourceTrend ? (
            <div className="bg-[#1F1F1F] rounded-2xl border border-[#FF0000]/30 p-10 text-center space-y-4 shadow-xl">
              <div className="w-14 h-14 rounded-2xl bg-[#FF0000]/10 border border-[#FF0000]/20 flex items-center justify-center mx-auto text-[#FF4E45]">
                <Sparkles className="w-7 h-7" />
              </div>
              <div className="space-y-1.5 max-w-md mx-auto">
                <span className="text-[10px] font-bold uppercase tracking-wider text-[#FF4E45] bg-[#FF0000]/10 px-2.5 py-1 rounded-full border border-[#FF0000]/20">
                  TREND LOADED & READY
                </span>
                <h3 className="font-bold text-white text-base mt-2">{sourceTrend.title}</h3>
                <p className="text-xs text-[#AAAAAA]">
                  By {sourceTrend.channel_title} • {sourceTrend.category} • {sourceTrend.view_count.toLocaleString()} views
                </p>
              </div>
              <p className="text-xs text-[#C0C0C0] max-w-lg mx-auto">
                Click below to transform this viral insight into a customized, multi-scene video script with narration, visual prompts, and scene cues.
              </p>
              <button
                onClick={(e) => handleGenerateScript(e as any)}
                disabled={generating}
                className="yt-btn-primary py-2.5 px-6 text-xs inline-flex items-center space-x-2 shadow-lg"
              >
                {generating ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    <span>Synthesizing Scene Blueprint...</span>
                  </>
                ) : (
                  <>
                    <Sparkles className="w-4 h-4" />
                    <span>Generate Multi-Scene Script Now</span>
                  </>
                )}
              </button>
            </div>
          ) : (
            <div className="bg-[#1F1F1F] rounded-2xl border border-[#333333] p-12 text-center space-y-3">
              <FileText className="w-12 h-12 text-[#AAAAAA] mx-auto opacity-40" />
              <h3 className="font-semibold text-white text-sm">No Script Selected</h3>
              <p className="text-xs text-[#AAAAAA]">
                Fill out the configuration on the left or select an originating trend to generate a script.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
