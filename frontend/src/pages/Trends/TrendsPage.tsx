import React, { useState, useEffect } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { Trend, TrendAnalysis } from '../../types';
import { VideoCard } from '../../components/common/VideoCard';
import { ChipFilter } from '../../components/common/ChipFilter';
import {
  Flame, LayoutGrid, List, SlidersHorizontal, Sparkles,
  ExternalLink, ArrowRight, ShieldAlert, Plus, CheckCircle2, X,
  Search, Hash, RefreshCw
} from 'lucide-react';

export const TrendsPage: React.FC = () => {
  const [trends, setTrends] = useState<Trend[]>([]);
  const [loading, setLoading] = useState(true);
  const [category, setCategory] = useState('All');
  const [region, setRegion] = useState('All');
  const [format, setFormat] = useState('All');
  const [datePreset, setDatePreset] = useState('All');
  const [sortBy, setSortBy] = useState('trend_score');
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  
  // Search & Hashtags State
  const [searchTerm, setSearchTerm] = useState('');
  const [autoSyncing, setAutoSyncing] = useState(false);

  // Analysis Modal State
  const [selectedTrend, setSelectedTrend] = useState<Trend | null>(null);
  const [analysis, setAnalysis] = useState<TrendAnalysis | null>(null);
  const [analyzing, setAnalyzing] = useState(false);
  
  // Import Modal State
  const [showImport, setShowImport] = useState(false);
  const [importUrl, setImportUrl] = useState('');
  const [importing, setImporting] = useState(false);
  const [importError, setImportError] = useState<string | null>(null);
  const [syncing, setSyncing] = useState(false);

  const navigate = useNavigate();

  const quickHashtags = ['#shorts', '#ai', '#robotics', '#deepseek', '#quantum', '#technology', '#coding'];

  const handleSyncLive = async () => {
    setSyncing(true);
    try {
      const liveTrends = await api.syncLiveTrends({
        query: searchTerm.trim() ? searchTerm.trim() : undefined,
        category: category !== 'All' ? category : undefined,
        region: region !== 'All' ? region : undefined,
        format: format !== 'All' ? format : undefined,
        limit: 15,
      });
      setTrends(liveTrends);
    } catch (e) {
      console.error(e);
    } finally {
      setSyncing(false);
    }
  };

  const handleSearchSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchTerm.trim()) {
      fetchTrends();
      return;
    }
    setAutoSyncing(true);
    setLoading(true);
    try {
      // Auto fetch and sync live matching this hashtag or keyword directly from YouTube
      const liveTrends = await api.syncLiveTrends({
        query: searchTerm.trim(),
        category: category !== 'All' ? category : undefined,
        region: region !== 'All' ? region : undefined,
        format: format !== 'All' ? format : undefined,
        limit: 15,
      });
      setTrends(liveTrends);
    } catch (e) {
      console.error(e);
    } finally {
      setAutoSyncing(false);
      setLoading(false);
    }
  };

  const handleTagClick = async (tag: string) => {
    setSearchTerm(tag);
    setAutoSyncing(true);
    setLoading(true);
    try {
      const liveTrends = await api.syncLiveTrends({
        query: tag,
        category: category !== 'All' ? category : undefined,
        region: region !== 'All' ? region : undefined,
        format: tag.toLowerCase() === '#shorts' ? 'Shorts' : (format !== 'All' ? format : undefined),
        limit: 15,
      });
      setTrends(liveTrends);
      if (tag.toLowerCase() === '#shorts') {
        setFormat('Shorts');
      }
    } catch (e) {
      console.error(e);
    } finally {
      setAutoSyncing(false);
      setLoading(false);
    }
  };

  const categories = ['All', 'Science & Technology', 'Entertainment', 'Education', 'Howto & Style'];
  const regions = ['All', 'US', 'GB', 'IN', 'DE'];
  const formats = ['All', 'Long-form', 'Shorts'];
  const datePresets = [
    { label: 'All Time', val: 'All' },
    { label: 'Last 24 Hours', val: '24h' },
    { label: 'Last 7 Days', val: '7d' },
    { label: 'Last 30 Days', val: '30d' },
  ];

  const fetchTrends = async () => {
    setLoading(true);
    try {
      const data = await api.getTrends({
        category: category !== 'All' ? category : undefined,
        region: region !== 'All' ? region : undefined,
        format: format !== 'All' ? format : undefined,
        search: searchTerm.trim() ? searchTerm.trim() : undefined,
        date_preset: datePreset !== 'All' ? datePreset : undefined,
        sort_by: sortBy,
      });
      setTrends(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTrends();
  }, [category, region, format, datePreset, sortBy]);

  const handleOpenAnalysis = async (trend: Trend) => {
    setSelectedTrend(trend);
    setAnalysis(trend.analysis || null);
    if (!trend.analysis) {
      setAnalyzing(true);
      try {
        const result = await api.analyzeTrend(trend.id);
        setAnalysis(result);
      } catch (e) {
        console.error(e);
      } finally {
        setAnalyzing(false);
      }
    }
  };

  const handleImportSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const cleanedUrl = importUrl.trim();
    if (!cleanedUrl) return;
    setImporting(true);
    setImportError(null);
    try {
      const importedTrend = await api.importTrendUrl({
        url: cleanedUrl,
        platform: 'YouTube',
        category: category !== 'All' ? category : 'Science & Technology',
        region: region !== 'All' ? region : 'US',
      });
      setImportUrl('');
      setShowImport(false);
      setTrends((prev) => [importedTrend, ...prev.filter((t) => t.id !== importedTrend.id)]);
      handleOpenAnalysis(importedTrend);
    } catch (err: any) {
      console.error(err);
      setImportError(err?.message || 'Failed to import YouTube URL. Please verify the link is public and try again.');
    } finally {
      setImporting(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <h1 className="text-2xl font-bold tracking-tight text-white">Trend Intelligence</h1>
            <span className="flex items-center space-x-1 px-2 py-0.5 rounded-full bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30 text-xs font-semibold">
              <Flame className="w-3.5 h-3.5 fill-[#FF0000]" />
              <span>LIVE VIRAL RADAR</span>
            </span>
          </div>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Discover trending YouTube content, monitor retention algorithms, and analyze psychological hooks in real time.
          </p>
        </div>

        <div className="flex items-center space-x-2">
          {/* Sync Live YouTube Trends Button */}
          <button
            onClick={handleSyncLive}
            disabled={syncing}
            className="yt-btn-primary text-xs flex items-center space-x-1.5 shadow"
          >
            <Flame className={`w-3.5 h-3.5 ${syncing ? 'animate-spin' : ''}`} />
            <span>{syncing ? 'Fetching Live YouTube...' : 'Sync Live Trends'}</span>
          </button>

          {/* Import URL Button */}
          <button
            onClick={() => setShowImport(true)}
            className="yt-btn-secondary text-xs flex items-center space-x-1.5"
          >
            <Plus className="w-3.5 h-3.5" />
            <span>Import Video URL</span>
          </button>

          {/* Grid / List Toggle */}
          <div className="flex items-center bg-[#272727] rounded-lg p-0.5 border border-[#3F3F3F]">
            <button
              onClick={() => setViewMode('grid')}
              className={`p-1.5 rounded-md transition-colors ${
                viewMode === 'grid' ? 'bg-[#383838] text-white shadow' : 'text-[#AAAAAA] hover:text-white'
              }`}
              title="Grid View"
            >
              <LayoutGrid className="w-4 h-4" />
            </button>
            <button
              onClick={() => setViewMode('list')}
              className={`p-1.5 rounded-md transition-colors ${
                viewMode === 'list' ? 'bg-[#383838] text-white shadow' : 'text-[#AAAAAA] hover:text-white'
              }`}
              title="List View"
            >
              <List className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Search with Hashtags or Keywords with Auto-Fetch & Real-time Live Sync */}
      <div className="bg-[#1F1F1F] p-4 rounded-2xl border border-[#333333] space-y-3 shadow-md">
        <form onSubmit={handleSearchSubmit} className="flex items-center gap-2">
          <div className="relative flex-1">
            <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#717171]">
              <Search className="w-4 h-4 text-[#FF4E45]" />
            </div>
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search hashtags or keywords (e.g. #shorts, #ai, robotics, deepseek, quantum)..."
              className="w-full bg-[#121212] border border-[#383838] rounded-xl pl-10 pr-28 py-2.5 text-xs text-white placeholder-[#717171] focus:outline-none focus:border-[#FF0000] transition-colors"
            />
            {searchTerm && (
              <button
                type="button"
                onClick={() => {
                  setSearchTerm('');
                  fetchTrends();
                }}
                className="absolute inset-y-0 right-32 pr-2 flex items-center text-[#717171] hover:text-white"
                title="Clear Search"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            )}
            <button
              type="submit"
              disabled={autoSyncing}
              className="absolute right-1.5 top-1.5 bottom-1.5 px-3.5 rounded-lg bg-[#FF0000] hover:bg-[#CC0000] text-white text-[11px] font-semibold flex items-center space-x-1.5 shadow transition-all disabled:opacity-50"
            >
              {autoSyncing ? (
                <>
                  <RefreshCw className="w-3 h-3 animate-spin" />
                  <span>Syncing...</span>
                </>
              ) : (
                <>
                  <Sparkles className="w-3 h-3" />
                  <span>Auto-Sync</span>
                </>
              )}
            </button>
          </div>
        </form>

        {/* Trending Hashtag Quick Pills */}
        <div className="flex items-center space-x-2 text-xs overflow-x-auto no-scrollbar pt-1">
          <span className="text-[11px] text-[#717171] font-medium shrink-0 flex items-center space-x-1">
            <Hash className="w-3 h-3 text-[#FF0000]" />
            <span>Trending Tags:</span>
          </span>
          {quickHashtags.map((tag) => (
            <button
              key={tag}
              onClick={() => handleTagClick(tag)}
              className={`px-2.5 py-1 rounded-full text-[11px] font-medium shrink-0 transition-all ${
                searchTerm.toLowerCase() === tag.toLowerCase()
                  ? 'bg-[#FF0000] text-white shadow'
                  : 'bg-[#272727] text-[#AAAAAA] hover:text-white hover:bg-[#333333]'
              }`}
            >
              {tag}
            </button>
          ))}
        </div>
      </div>

      {/* Primary Category Chips */}
      <ChipFilter options={categories} selected={category} onSelect={setCategory} />

      {/* Sub-Filters: Region, Format, Date Presets, Sort By */}
      <div className="bg-[#1F1F1F] p-3.5 rounded-xl border border-[#333333] flex flex-wrap items-center justify-between gap-4 text-xs">
        <div className="flex flex-wrap items-center gap-4">
          {/* Format Selector */}
          <div className="flex items-center space-x-1.5">
            <span className="text-[#AAAAAA]">Format:</span>
            <div className="flex items-center space-x-1 bg-[#121212] p-0.5 rounded-md border border-[#333333]">
              {formats.map((f) => (
                <button
                  key={f}
                  onClick={() => setFormat(f)}
                  className={`px-2 py-1 rounded text-[11px] font-medium ${
                    format === f ? 'bg-[#383838] text-white' : 'text-[#AAAAAA] hover:text-white'
                  }`}
                >
                  {f}
                </button>
              ))}
            </div>
          </div>

          {/* Region Selector */}
          <div className="flex items-center space-x-1.5">
            <span className="text-[#AAAAAA]">Region:</span>
            <div className="flex items-center space-x-1 bg-[#121212] p-0.5 rounded-md border border-[#333333]">
              {regions.map((r) => (
                <button
                  key={r}
                  onClick={() => setRegion(r)}
                  className={`px-2 py-1 rounded text-[11px] font-medium ${
                    region === r ? 'bg-[#383838] text-white' : 'text-[#AAAAAA] hover:text-white'
                  }`}
                >
                  {r}
                </button>
              ))}
            </div>
          </div>

          {/* Date Presets */}
          <div className="flex items-center space-x-1.5">
            <span className="text-[#AAAAAA]">Date:</span>
            <div className="flex items-center space-x-1 bg-[#121212] p-0.5 rounded-md border border-[#333333]">
              {datePresets.map((d) => (
                <button
                  key={d.val}
                  onClick={() => setDatePreset(d.val)}
                  className={`px-2 py-1 rounded text-[11px] font-medium ${
                    datePreset === d.val ? 'bg-[#383838] text-white' : 'text-[#AAAAAA] hover:text-white'
                  }`}
                >
                  {d.label}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Sort By Dropdown */}
        <div className="flex items-center space-x-2">
          <span className="text-[#AAAAAA]">Sort By:</span>
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value)}
            className="bg-[#121212] border border-[#383838] text-white text-xs rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-[#3EA6FF]"
          >
            <option value="trend_score">Trend Virality Score</option>
            <option value="velocity_score">Hourly Velocity</option>
            <option value="view_count">Total Views</option>
            <option value="published_at">Recently Published</option>
          </select>
        </div>
      </div>

      {/* Videos List / Grid */}
      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3, 4, 5, 6].map((n) => (
            <div key={n} className="yt-card aspect-video animate-pulse bg-[#1F1F1F] rounded-xl" />
          ))}
        </div>
      ) : trends.length === 0 ? (
        <div className="text-center py-16 bg-[#1F1F1F] rounded-2xl border border-[#333333]">
          <Flame className="w-12 h-12 text-[#FF0000] mx-auto mb-3 opacity-50" />
          <h3 className="text-base font-semibold text-white">No trending videos match your filters</h3>
          <p className="text-xs text-[#AAAAAA] mt-1">Try broadening your region or date preset.</p>
        </div>
      ) : viewMode === 'grid' ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {trends.map((t) => (
            <VideoCard key={t.id} trend={t} onAnalyze={handleOpenAnalysis} viewMode="grid" />
          ))}
        </div>
      ) : (
        <div className="space-y-3">
          {trends.map((t) => (
            <VideoCard key={t.id} trend={t} onAnalyze={handleOpenAnalysis} viewMode="list" />
          ))}
        </div>
      )}

      {/* AI Trend Strategy Analysis Modal */}
      {selectedTrend && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#1F1F1F] border border-[#3F3F3F] rounded-2xl max-w-2xl w-full max-h-[85vh] shadow-2xl flex flex-col overflow-hidden">
            {/* Modal Header */}
            <div className="p-5 border-b border-[#333333] flex items-center justify-between shrink-0 bg-[#1F1F1F]">
              <div className="flex items-center space-x-2">
                <div className="w-7 h-7 rounded-lg bg-[#FF0000] flex items-center justify-center text-white">
                  <Sparkles className="w-4 h-4" />
                </div>
                <div>
                  <h3 className="font-bold text-sm text-white">AI Trend Strategy Analysis</h3>
                  <p className="text-[11px] text-[#AAAAAA] truncate max-w-md">{selectedTrend.title}</p>
                </div>
              </div>
              <button
                onClick={() => setSelectedTrend(null)}
                className="p-1.5 rounded-full hover:bg-[#282828] text-[#AAAAAA] hover:text-white"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            {/* Scrollable Modal Body */}
            <div className="p-6 space-y-6 overflow-y-auto flex-1">
              {analyzing ? (
                <div className="py-12 text-center space-y-3">
                  <div className="w-8 h-8 border-2 border-[#FF0000] border-t-transparent rounded-full animate-spin mx-auto" />
                  <p className="text-xs text-[#E0E0E0] font-medium">Deconstructing viral hook and psychological vectors...</p>
                </div>
              ) : analysis ? (
                <div className="space-y-5 text-xs">
                  {/* Virality Potential Score Card */}
                  <div className="bg-[#282828] p-4 rounded-xl border border-[#3A3A3A] flex items-center justify-between">
                    <div>
                      <span className="text-[10px] uppercase font-bold text-[#AAAAAA] tracking-wider">Creation Potential Score</span>
                      <h4 className="text-xl font-bold text-white mt-0.5">{analysis.creation_potential_score} / 10</h4>
                      <p className="text-[11px] text-[#2BA640] font-medium">High opportunity for an original authority video</p>
                    </div>
                    <div className="w-12 h-12 rounded-full bg-[#FF0000]/20 border border-[#FF0000] flex items-center justify-center font-bold text-base text-[#FF4E45]">
                      {analysis.creation_potential_score}
                    </div>
                  </div>

                  {/* Opening Hook Analysis */}
                  <div className="space-y-1.5">
                    <h5 className="font-bold text-white text-xs uppercase tracking-wide text-[#3EA6FF]">1. Opening Hook Deconstruction</h5>
                    <p className="text-[#D0D0D0] leading-relaxed bg-[#151515] p-3 rounded-lg border border-[#2B2B2B]">
                      {analysis.hook_analysis}
                    </p>
                  </div>

                  {/* Storytelling Technique */}
                  <div className="space-y-1.5">
                    <h5 className="font-bold text-white text-xs uppercase tracking-wide text-[#3EA6FF]">2. Storytelling Technique</h5>
                    <p className="text-[#D0D0D0] leading-relaxed bg-[#151515] p-3 rounded-lg border border-[#2B2B2B]">
                      {analysis.storytelling_technique}
                    </p>
                  </div>

                  {/* Emotional Triggers */}
                  <div className="space-y-1.5">
                    <h5 className="font-bold text-white text-xs uppercase tracking-wide text-[#3EA6FF]">3. Emotional Triggers</h5>
                    <div className="flex flex-wrap gap-2">
                      {analysis.emotional_triggers?.map((trig, idx) => (
                        <span key={idx} className="px-2.5 py-1 rounded-full bg-[#FF0000]/15 text-[#FF4E45] border border-[#FF0000]/30 font-medium text-[11px]">
                          {trig}
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Actionable Recommendations */}
                  <div className="space-y-1.5">
                    <h5 className="font-bold text-white text-xs uppercase tracking-wide text-[#3EA6FF]">4. Creator Recommendations</h5>
                    <ul className="space-y-1 bg-[#151515] p-3 rounded-lg border border-[#2B2B2B]">
                      {analysis.actionable_recommendations?.map((rec, idx) => (
                        <li key={idx} className="flex items-start space-x-2 text-[#D0D0D0]">
                          <CheckCircle2 className="w-3.5 h-3.5 text-[#2BA640] shrink-0 mt-0.5" />
                          <span>{rec}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  {/* Suggested Video Angles */}
                  <div className="space-y-1.5">
                    <h5 className="font-bold text-white text-xs uppercase tracking-wide text-[#3EA6FF]">5. Suggested Original Angles</h5>
                    <div className="space-y-1.5">
                      {analysis.suggested_video_angles?.map((angle, idx) => (
                        <div key={idx} className="bg-[#242424] p-2.5 rounded-lg border border-[#383838] font-medium text-white flex items-center justify-between">
                          <span>{angle}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ) : null}
            </div>

            {/* Modal Footer with CTA */}
            <div className="p-4 border-t border-[#333333] shrink-0 bg-[#1F1F1F] flex items-center justify-between">
              <button
                onClick={() => setSelectedTrend(null)}
                className="yt-btn-secondary text-xs"
              >
                Close
              </button>

              <button
                onClick={() => {
                  navigate(`/scripts?trend_id=${selectedTrend.id}`);
                }}
                className="yt-btn-primary flex items-center space-x-2 text-xs shadow-lg"
              >
                <Sparkles className="w-4 h-4" />
                <span>Create Content From This Trend</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Manual URL Import Modal */}
      {showImport && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#1F1F1F] border border-[#3F3F3F] rounded-2xl max-w-md w-full p-6 space-y-4 shadow-2xl">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-sm text-white">Import Video URL</h3>
              <button onClick={() => setShowImport(false)} className="text-[#AAAAAA] hover:text-white">
                <X className="w-4 h-4" />
              </button>
            </div>
            <p className="text-xs text-[#AAAAAA]">
              Paste any public YouTube video or Short URL. The system will extract metrics and calculate its trend velocity.
            </p>
            <form onSubmit={handleImportSubmit} className="space-y-4">
              <input
                type="url"
                required
                value={importUrl}
                onChange={(e) => {
                  setImportUrl(e.target.value);
                  if (importError) setImportError(null);
                }}
                placeholder="https://www.youtube.com/watch?v=... or https://youtu.be/..."
                className="w-full bg-[#121212] border border-[#383838] rounded-xl px-3.5 py-2 text-xs text-white placeholder-[#717171] focus:outline-none focus:border-[#FF0000]"
              />
              {importError && (
                <div className="rounded-xl bg-[#FF0000]/10 border border-[#FF0000]/40 px-3 py-2 text-[11px] text-[#FF8A8A]">
                  {importError}
                </div>
              )}
              <div className="flex justify-end space-x-2">
                <button
                  type="button"
                  onClick={() => {
                    setShowImport(false);
                    setImportError(null);
                  }}
                  className="yt-btn-secondary text-xs"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={importing}
                  className="yt-btn-primary text-xs"
                >
                  {importing ? 'Importing...' : 'Import Video'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
