import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { VideoProject } from '../../types';
import {
  Film, Play, Pause, Volume2, Download, Scissors,
  Layers, Clock, Sparkles, ArrowLeft
} from 'lucide-react';

export const EditorPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const projectId = searchParams.get('project_id');
  const navigate = useNavigate();

  const [project, setProject] = useState<VideoProject | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);

  useEffect(() => {
    if (projectId) {
      api.getVideoProjectById(projectId).then(setProject).catch(console.error);
    } else {
      api.getVideoProjects().then((projects) => {
        if (projects.length > 0) setProject(projects[0]);
      }).catch(console.error);
    }
  }, [projectId]);

  return (
    <div className="space-y-6">
      {/* Top Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <button
            onClick={() => navigate('/video-lab')}
            className="p-2 rounded-full hover:bg-[#272727] text-[#AAAAAA] hover:text-white"
          >
            <ArrowLeft className="w-4 h-4" />
          </button>
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-white">Video Editor & Timeline</h1>
            <p className="text-xs text-[#AAAAAA] mt-0.5">
              Multi-track composition preview, audio waveforms, subtitles, and final FFmpeg export.
            </p>
          </div>
        </div>

        {project?.rendered_video_url && (
          <a
            href={project.rendered_video_url}
            download
            className="yt-btn-primary text-xs flex items-center space-x-1.5 shadow"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Export Master MP4</span>
          </a>
        )}
      </div>

      {project ? (
        <div className="space-y-6">
          {/* Main Video Monitor */}
          <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-4 flex flex-col items-center">
            <div className="w-full max-w-4xl aspect-video bg-black rounded-xl overflow-hidden shadow-2xl relative">
              {project.rendered_video_url ? (
                <video
                  controls
                  src={project.rendered_video_url}
                  poster={project.thumbnail_url || undefined}
                  className="w-full h-full object-contain"
                />
              ) : (
                <div className="w-full h-full flex flex-col items-center justify-center space-y-2 text-[#717171]">
                  <Film className="w-12 h-12" />
                  <p className="text-xs">Render video in Video Generation Lab to view final composition</p>
                </div>
              )}
            </div>

            {/* Video Metadata Bar */}
            <div className="w-full max-w-4xl flex items-center justify-between pt-3 text-xs text-[#AAAAAA]">
              <span className="font-semibold text-white">{project.title}</span>
              <div className="flex items-center space-x-3">
                <span>{project.resolution}</span>
                <span>•</span>
                <span>{project.aspect_ratio}</span>
                <span>•</span>
                <span className="font-mono text-[#2BA640]">{project.total_duration_seconds.toFixed(1)}s</span>
              </div>
            </div>
          </div>

          {/* Multi-Track Timeline */}
          <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-[#2D2D2D] pb-3">
              <div className="flex items-center space-x-2">
                <Layers className="w-4 h-4 text-[#FF0000]" />
                <h3 className="font-bold text-xs text-white uppercase tracking-wider">Scene Timeline</h3>
              </div>
              <span className="text-xs text-[#717171]">{project.scenes?.length || 0} Visual Clips</span>
            </div>

            {/* Track 1: Visual Scenes */}
            <div className="space-y-1.5">
              <span className="text-[10px] font-bold uppercase text-[#AAAAAA]">Track 1: Video Scenes</span>
              <div className="flex items-center space-x-2 overflow-x-auto pb-2 scrollbar-none">
                {project.scenes?.map((scene) => (
                  <div
                    key={scene.id}
                    className="h-20 w-36 bg-[#272727] rounded-xl border border-[#383838] p-2 flex flex-col justify-between shrink-0 relative overflow-hidden group cursor-pointer hover:border-[#FF0000]"
                  >
                    {scene.reference_image_url && (
                      <img
                        src={scene.reference_image_url}
                        alt=""
                        className="absolute inset-0 w-full h-full object-cover opacity-40 group-hover:opacity-60 transition-opacity"
                      />
                    )}
                    <span className="z-10 text-[10px] font-bold text-white bg-black/70 px-1.5 py-0.5 rounded w-max">
                      Scene {scene.scene_number}
                    </span>
                    <span className="z-10 text-[9px] font-mono text-[#AAAAAA] bg-black/70 px-1 rounded w-max">
                      {scene.duration_seconds}s
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Track 2: Narration Voiceover */}
            <div className="space-y-1.5">
              <span className="text-[10px] font-bold uppercase text-[#3EA6FF]">Track 2: Studio Voiceover</span>
              <div className="h-10 bg-[#151515] rounded-xl border border-[#2B2B2B] flex items-center px-4 space-x-2 overflow-hidden">
                <Volume2 className="w-3.5 h-3.5 text-[#3EA6FF] shrink-0" />
                <div className="flex-1 flex items-center space-x-1 h-4">
                  {[40, 60, 30, 80, 95, 70, 45, 85, 30, 90, 60, 75, 40, 80, 50, 70, 90, 60, 40].map((h, i) => (
                    <span
                      key={i}
                      style={{ height: `${h}%` }}
                      className="w-1 bg-[#3EA6FF]/60 rounded-full"
                    />
                  ))}
                </div>
                <span className="text-[10px] font-mono text-[#AAAAAA]">Synthesized Cadence</span>
              </div>
            </div>
          </div>
        </div>
      ) : (
        <div className="bg-[#1F1F1F] rounded-2xl border border-[#333333] p-12 text-center text-xs text-[#AAAAAA]">
          No video project found to edit. Direct a video in the Video Lab first!
        </div>
      )}
    </div>
  );
};
