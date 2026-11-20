import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { Trend, VideoProject } from '../../types';
import {
  Flame, Sparkles, Video, ArrowRight, Eye, ThumbsUp,
  Clock, CheckCircle2, TrendingUp, BarChart3, Users
} from 'lucide-react';

export const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const [trends, setTrends] = useState<Trend[]>([]);
  const [projects, setProjects] = useState<VideoProject[]>([]);
  const [analytics, setAnalytics] = useState<any>(null);

  useEffect(() => {
    api.getTrends().then(setTrends).catch(console.error);
    api.getVideoProjects().then(setProjects).catch(console.error);
    api.getAnalyticsOverview().then(setAnalytics).catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div className="bg-gradient-to-r from-[#1F1F1F] via-[#242424] to-[#1F1F1F] border border-[#333333] rounded-2xl p-6 flex flex-col md:flex-row items-start md:items-center justify-between gap-6 shadow-xl relative overflow-hidden">
        <div className="space-y-2 max-w-xl z-10">
          <div className="flex items-center space-x-2">
            <span className="w-2 h-2 rounded-full bg-[#2BA640] animate-pulse" />
            <span className="text-[10px] uppercase font-bold tracking-wider text-[#AAAAAA]">Autonomous Creator Studio</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            Apex AI Creator Lab
          </h1>
          <p className="text-xs text-[#AAAAAA] leading-relaxed">
            Discover viral trends across YouTube, automatically decompose hooks, generate scene-by-scene cinematic scripts, and render master videos with FFmpeg.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3 z-10">
          <button
            onClick={() => navigate('/trends')}
            className="yt-btn-primary flex items-center space-x-2 text-xs shadow-lg"
          >
            <Flame className="w-4 h-4 fill-white" />
            <span>Discover Trends</span>
          </button>
          <button
            onClick={() => navigate('/video-lab')}
            className="yt-btn-secondary flex items-center space-x-2 text-xs"
          >
            <Video className="w-4 h-4" />
            <span>Open Video Lab</span>
          </button>
        </div>

        {/* Ambient decorative gradient */}
        <div className="absolute right-0 top-0 bottom-0 w-96 bg-gradient-to-l from-[#FF0000]/10 to-transparent pointer-events-none" />
      </div>

      {/* Analytics Snapshot Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="yt-card p-4 space-y-1">
          <span className="text-[10px] uppercase font-bold text-[#AAAAAA]">Viral Trends Ingested</span>
          <div className="text-2xl font-bold text-white">{analytics?.total_trends_analyzed || trends.length}</div>
          <span className="text-[10px] text-[#2BA640] font-medium flex items-center">
            <TrendingUp className="w-3 h-3 mr-0.5" /> High velocity tracking active
          </span>
        </div>

        <div className="yt-card p-4 space-y-1">
          <span className="text-[10px] uppercase font-bold text-[#AAAAAA]">Scripts Generated</span>
          <div className="text-2xl font-bold text-white">{analytics?.total_scripts_generated || 3}</div>
          <span className="text-[10px] text-[#3EA6FF] font-medium">3-Act Narrative Architecture</span>
        </div>

        <div className="yt-card p-4 space-y-1">
          <span className="text-[10px] uppercase font-bold text-[#AAAAAA]">Rendered Master Videos</span>
          <div className="text-2xl font-bold text-white">{analytics?.ready_for_review_videos || projects.length}</div>
          <span className="text-[10px] text-[#2BA640] font-medium">FFmpeg 9.0 1080p Engine</span>
        </div>

        <div className="yt-card p-4 space-y-1">
          <span className="text-[10px] uppercase font-bold text-[#AAAAAA]">Est. Time Saved</span>
          <div className="text-2xl font-bold text-white">{analytics?.estimated_production_time_saved || '32 hours'}</div>
          <span className="text-[10px] text-[#AAAAAA]">Autonomous scene orchestration</span>
        </div>
      </div>

      {/* Main Grid: Latest Video Performance & Top Trends */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Latest Video Performance (5 Cols) */}
        <div className="lg:col-span-5 bg-[#1F1F1F] border border-[#333333] rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between border-b border-[#2D2D2D] pb-3">
            <h3 className="font-bold text-xs uppercase tracking-wider text-white">Latest Master Project</h3>
            <span className="text-[10px] text-[#3EA6FF] cursor-pointer hover:underline" onClick={() => navigate('/video-lab')}>
              View all projects
            </span>
          </div>

          {projects.length > 0 ? (
            <div className="space-y-4">
              <div className="aspect-video w-full rounded-xl overflow-hidden bg-black relative border border-[#333333]">
                <img
                  src={projects[0].thumbnail_url || 'https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=800'}
                  alt=""
                  className="w-full h-full object-cover"
                />
                <span className="absolute bottom-2 right-2 bg-black/85 text-[10px] px-1.5 py-0.5 rounded text-white font-mono">
                  {projects[0].total_duration_seconds.toFixed(1)}s
                </span>
              </div>

              <div className="space-y-1.5">
                <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#2BA640]/20 text-[#2BA640]">
                  {projects[0].status}
                </span>
                <h4 className="font-bold text-sm text-white">{projects[0].title}</h4>
                <p className="text-xs text-[#AAAAAA]">{projects[0].style_preset} • {projects[0].aspect_ratio}</p>
              </div>

              <button
                onClick={() => navigate(`/editor?project_id=${projects[0].id}`)}
                className="w-full yt-btn-secondary text-xs flex items-center justify-center space-x-1.5 py-2"
              >
                <Video className="w-3.5 h-3.5" />
                <span>Open in Video Editor</span>
              </button>
            </div>
          ) : (
            <div className="text-center py-8 text-xs text-[#AAAAAA] space-y-2">
              <p>No master videos produced yet.</p>
              <button onClick={() => navigate('/trends')} className="yt-btn-primary text-xs">
                Start From a Trend
              </button>
            </div>
          )}
        </div>

        {/* Top Viral Trends (7 Cols) */}
        <div className="lg:col-span-7 bg-[#1F1F1F] border border-[#333333] rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between border-b border-[#2D2D2D] pb-3">
            <div className="flex items-center space-x-2">
              <Flame className="w-4 h-4 text-[#FF0000] fill-[#FF0000]" />
              <h3 className="font-bold text-xs uppercase tracking-wider text-white">Top Velocity Trends</h3>
            </div>
            <button
              onClick={() => navigate('/trends')}
              className="text-xs text-[#3EA6FF] hover:underline flex items-center space-x-1"
            >
              <span>Explore All</span>
              <ArrowRight className="w-3 h-3" />
            </button>
          </div>

          <div className="divide-y divide-[#282828] space-y-1">
            {trends.slice(0, 4).map((trend) => (
              <div
                key={trend.id}
                onClick={() => navigate(`/scripts?trend_id=${trend.id}`)}
                className="py-3 flex items-center justify-between gap-4 group cursor-pointer hover:bg-[#282828]/50 px-2 rounded-xl transition-colors"
              >
                <div className="flex items-center space-x-3 overflow-hidden">
                  <div className="w-16 aspect-video rounded-lg overflow-hidden bg-black shrink-0 relative">
                    <img src={trend.thumbnail_url || ''} alt="" className="w-full h-full object-cover" />
                  </div>
                  <div className="overflow-hidden">
                    <h5 className="font-medium text-xs text-white truncate group-hover:text-[#3EA6FF] transition-colors">
                      {trend.title}
                    </h5>
                    <p className="text-[11px] text-[#AAAAAA]">{trend.channel_title} • {trend.category}</p>
                  </div>
                </div>

                <div className="flex items-center space-x-3 shrink-0">
                  <div className="text-right">
                    <span className="text-[11px] font-bold text-[#FF4E45]">{trend.trend_score.toFixed(1)}</span>
                    <span className="block text-[10px] text-[#717171]">SCORE</span>
                  </div>
                  <button className="p-1.5 rounded-full hover:bg-[#383838] text-[#AAAAAA] group-hover:text-white">
                    <Sparkles className="w-4 h-4 text-[#FF0000]" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
