import React, { useEffect, useState } from 'react';
import {
  Workflow, Plus, Play, Clock, ShieldCheck, Zap, Youtube, Instagram,
  Trash2, CheckCircle2, XCircle, RefreshCw, Link2, Sparkles, X, Eye, ChevronRight
} from 'lucide-react';
import { api } from '../../services/api';
import {
  PipelineRun, PlatformConnection, VideoPipeline, VideoStyle
} from '../../types';
import { useStudioStore } from '../../store/useStudioStore';

const STATUS_BADGE: Record<string, string> = {
  PENDING: 'bg-zinc-700/60 text-zinc-200',
  FETCHING_DATA: 'bg-blue-500/20 text-blue-300',
  GENERATING_SCRIPT: 'bg-indigo-500/20 text-indigo-300',
  GENERATING_VIDEO: 'bg-purple-500/20 text-purple-300',
  GENERATING_THUMBNAIL: 'bg-pink-500/20 text-pink-300',
  AWAITING_APPROVAL: 'bg-amber-500/20 text-amber-300 border border-amber-500/40',
  PUBLISHING: 'bg-cyan-500/20 text-cyan-300',
  COMPLETED: 'bg-[#2BA640]/20 text-[#2BA640]',
  REJECTED: 'bg-zinc-600/30 text-zinc-400',
  FAILED: 'bg-[#FF0000]/20 text-[#FF8A8A]',
};

export const VideoPipelinePage: React.FC = () => {
  const { currentChannel } = useStudioStore();
  const [pipelines, setPipelines] = useState<VideoPipeline[]>([]);
  const [runs, setRuns] = useState<PipelineRun[]>([]);
  const [connections, setConnections] = useState<PlatformConnection[]>([]);
  const [styles, setStyles] = useState<VideoStyle[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedRun, setSelectedRun] = useState<PipelineRun | null>(null);

  // HIL Edit State per run
  const [hilEdits, setHilEdits] = useState<Record<string, { title: string; description: string; hashtags: string }>>({});
  const [approvingId, setApprovingId] = useState<string | null>(null);

  // Create / Edit Pipeline Modal
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [activeTab, setActiveTab] = useState<0 | 1 | 2 | 3>(0);
  const [editingPipelineId, setEditingPipelineId] = useState<string | null>(null);
  const [savingPipeline, setSavingPipeline] = useState(false);
  const [formName, setFormName] = useState('AI Daily News & Open Source Tools');
  const [formDesc, setFormDesc] = useState('Daily digest of top AI breakthroughs and trending open-source repositories.');
  const [formQuery, setFormQuery] = useState('AI daily news and best open source tools');
  const [formSources, setFormSources] = useState<string[]>(['ai_news', 'github_opensource']);
  const [formMaxItems, setFormMaxItems] = useState(5);
  const [formFormat, setFormFormat] = useState('Shorts');
  const [formDuration, setFormDuration] = useState('60 sec');
  const [formLanguage, setFormLanguage] = useState('en');
  const [formTone, setFormTone] = useState('High-Energy Fast Paced');
  const [formStylePreset, setFormStylePreset] = useState('stick-explainer');
  const [formCustomInstructions, setFormCustomInstructions] = useState('Focus on practical takeaways, crisp pacing, and clear tool demos.');
  const [formApprovalMode, setFormApprovalMode] = useState<'HIL' | 'AUTO_APPROVE'>('HIL');
  const [formScheduleType, setFormScheduleType] = useState<'MANUAL' | 'INTERVAL' | 'CRON'>('CRON');
  const [formCron, setFormCron] = useState('0 9 * * *');
  const [formIntervalMins, setFormIntervalMins] = useState(1440);
  const [formVideosPerRun, setFormVideosPerRun] = useState(1);
  const [targetYouTube, setTargetYouTube] = useState(true);
  const [targetInstagram, setTargetInstagram] = useState(true);
  const [ytConnectionId, setYtConnectionId] = useState('');
  const [igConnectionId, setIgConnectionId] = useState('');
  const [ytPrivacy, setYtPrivacy] = useState('private');

  // Platform Connections Modal
  const [showConnModal, setShowConnModal] = useState(false);
  const [connPlatform, setConnPlatform] = useState<'YouTube' | 'Instagram'>('YouTube');
  const [connName, setConnName] = useState('');
  const [ytClientId, setYtClientId] = useState('');
  const [ytClientSecret, setYtClientSecret] = useState('');
  const [ytRefreshToken, setYtRefreshToken] = useState('');
  const [igUserId, setIgUserId] = useState('');
  const [igAccessToken, setIgAccessToken] = useState('');
  const [connTestMsg, setConnTestMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [testingConn, setTestingConn] = useState(false);

  const loadAll = async () => {
    try {
      const [pData, rData, cData, sData] = await Promise.all([
        api.getPipelines(),
        api.getPipelineRuns(),
        api.getPlatformConnections(),
        api.getVideoStyles().catch(() => []),
      ]);
      setPipelines(pData);
      setRuns(rData);
      setConnections(cData);
      setStyles(sData);

      // Initialize HIL edit buffers
      setHilEdits((prev) => {
        const next = { ...prev };
        for (const r of rData) {
          if (r.status === 'AWAITING_APPROVAL' && !next[r.id]) {
            next[r.id] = {
              title: r.generated_title || 'AI Daily Update',
              description: r.generated_description || '',
              hashtags: (r.generated_hashtags || []).join(' '),
            };
          }
        }
        return next;
      });
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
    const timer = setInterval(() => {
      api.getPipelineRuns().then(setRuns).catch(() => {});
      api.getPipelines().then(setPipelines).catch(() => {});
    }, 6000);
    return () => clearInterval(timer);
  }, []);

  const pendingApprovals = runs.filter((r) => r.status === 'AWAITING_APPROVAL');

  const toggleSource = (src: string) => {
    setFormSources((prev) =>
      prev.includes(src) ? prev.filter((s) => s !== src) : [...prev, src]
    );
  };

  const openCreateModal = (existing?: VideoPipeline) => {
    if (existing) {
      setEditingPipelineId(existing.id);
      setFormName(existing.name);
      setFormDesc(existing.description || '');
      setFormQuery(existing.data_criteria?.query || '');
      setFormSources(existing.data_criteria?.sources || ['ai_news', 'github_opensource']);
      setFormMaxItems(existing.data_criteria?.max_items || 5);
      setFormFormat(existing.script_config?.video_format || 'Shorts');
      setFormDuration(existing.script_config?.target_duration || '60 sec');
      setFormLanguage(existing.script_config?.language || 'en');
      setFormTone(existing.script_config?.tone || 'High-Energy Fast Paced');
      setFormStylePreset(existing.script_config?.style_preset || 'stick-explainer');
      setFormCustomInstructions(existing.script_config?.custom_instructions || '');
      setFormApprovalMode((existing.approval_mode as 'HIL' | 'AUTO_APPROVE') || 'HIL');
      setFormScheduleType((existing.schedule_type as any) || 'MANUAL');
      setFormCron(existing.cron_expression || '0 9 * * *');
      setFormIntervalMins(existing.interval_minutes || 1440);
      setFormVideosPerRun(Number((existing.script_config as any)?.videos_per_run || 1));
      const yt = existing.publish_targets?.find((t) => t.platform === 'YouTube');
      const ig = existing.publish_targets?.find((t) => t.platform === 'Instagram');
      setTargetYouTube(!!yt);
      setTargetInstagram(!!ig);
      setYtConnectionId(yt?.connection_id || '');
      setIgConnectionId(ig?.connection_id || '');
      setYtPrivacy(yt?.privacy_status || 'private');
    } else {
      setEditingPipelineId(null);
    }
    setActiveTab(0);
    setShowCreateModal(true);
  };

  const handleSavePipeline = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingPipeline(true);
    try {
      const targets = [];
      if (targetYouTube) {
        targets.push({
          platform: 'YouTube',
          connection_id: ytConnectionId || undefined,
          privacy_status: ytPrivacy,
        });
      }
      if (targetInstagram) {
        targets.push({
          platform: 'Instagram',
          connection_id: igConnectionId || undefined,
          privacy_status: 'public',
        });
      }

      const payload = {
        name: formName,
        description: formDesc,
        channel_id: currentChannel?.id,
        is_enabled: true,
        schedule_type: formScheduleType,
        cron_expression: formScheduleType === 'CRON' ? formCron : null,
        interval_minutes: formScheduleType === 'INTERVAL' ? formIntervalMins : null,
        data_criteria: {
          query: formQuery,
          sources: formSources.length > 0 ? formSources : ['ai_news'],
          max_items: formMaxItems,
          recency_hours: 48,
        },
        script_config: {
          video_format: formFormat,
          target_duration: formDuration,
          language: formLanguage,
          tone: formTone,
          style_preset: formStylePreset,
          custom_instructions: formCustomInstructions,
          videos_per_run: formVideosPerRun,
        },
        approval_mode: formApprovalMode,
        publish_targets: targets,
      };

      if (editingPipelineId) {
        await api.updatePipeline(editingPipelineId, payload);
      } else {
        await api.createPipeline(payload);
      }
      setShowCreateModal(false);
      await loadAll();
    } catch (err) {
      console.error(err);
    } finally {
      setSavingPipeline(false);
    }
  };

  const handleRunNow = async (pipelineId: string) => {
    try {
      const run = await api.runPipelineNow(pipelineId);
      setRuns((prev) => [run, ...prev]);
      setSelectedRun(run);
    } catch (err) {
      console.error(err);
    }
  };

  const handleToggleEnabled = async (pipeline: VideoPipeline) => {
    try {
      const updated = await api.updatePipeline(pipeline.id, { is_enabled: !pipeline.is_enabled });
      setPipelines((prev) => prev.map((p) => (p.id === pipeline.id ? updated : p)));
    } catch (err) {
      console.error(err);
    }
  };

  const handleDeletePipeline = async (id: string) => {
    try {
      await api.deletePipeline(id);
      setPipelines((prev) => prev.filter((p) => p.id !== id));
    } catch (err) {
      console.error(err);
    }
  };

  const handleApproveRun = async (run: PipelineRun) => {
    setApprovingId(run.id);
    try {
      const edit = hilEdits[run.id];
      const hashtags = edit?.hashtags
        ? edit.hashtags.split(/\s+/).filter(Boolean).map((t) => (t.startsWith('#') ? t : `#${t}`))
        : run.generated_hashtags;
      const updated = await api.approvePipelineRun(run.id, {
        title: edit?.title || run.generated_title,
        description: edit?.description || run.generated_description,
        hashtags,
      });
      setRuns((prev) => prev.map((r) => (r.id === run.id ? updated : r)));
    } catch (err) {
      console.error(err);
    } finally {
      setApprovingId(null);
    }
  };

  const handleRejectRun = async (runId: string) => {
    try {
      const updated = await api.rejectPipelineRun(runId, 'Rejected by user during HIL review');
      setRuns((prev) => prev.map((r) => (r.id === runId ? updated : r)));
    } catch (err) {
      console.error(err);
    }
  };

  const getCredsPayload = () => {
    if (connPlatform === 'YouTube') {
      return {
        client_id: ytClientId.trim(),
        client_secret: ytClientSecret.trim(),
        refresh_token: ytRefreshToken.trim(),
      };
    }
    return {
      ig_user_id: igUserId.trim(),
      access_token: igAccessToken.trim(),
    };
  };

  const handleTestConnection = async () => {
    setTestingConn(true);
    setConnTestMsg(null);
    try {
      const res = await api.testPlatformConnection({
        platform: connPlatform,
        credentials_json: getCredsPayload(),
      });
      if (res.ok) {
        setConnTestMsg({ ok: true, text: `Connected to ${res.account_name}` });
        if (!connName && res.account_name) setConnName(res.account_name);
      } else {
        setConnTestMsg({ ok: false, text: res.error || 'Connection test failed' });
      }
    } catch (err: any) {
      setConnTestMsg({ ok: false, text: err?.message || 'Test failed' });
    } finally {
      setTestingConn(false);
    }
  };

  const handleSaveConnection = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.savePlatformConnection({
        platform: connPlatform,
        account_name: connName || `${connPlatform} Account`,
        credentials_json: getCredsPayload(),
      });
      setConnName('');
      setConnTestMsg(null);
      await loadAll();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
            <Workflow className="w-6 h-6 text-[#FF0000]" />
            <span>Video Pipeline</span>
          </h1>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Automate daily AI news &amp; open-source research, script &amp; video rendering, HIL approval, and YouTube / Instagram publishing.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            onClick={() => setShowConnModal(true)}
            className="yt-btn-secondary flex items-center space-x-2 text-xs"
          >
            <Link2 className="w-3.5 h-3.5 text-[#3EA6FF]" />
            <span>Connect YouTube / Instagram ({connections.length})</span>
          </button>
          <button
            onClick={() => openCreateModal()}
            className="yt-btn-primary flex items-center space-x-2 text-xs shadow-lg"
          >
            <Plus className="w-4 h-4" />
            <span>Create Pipeline</span>
          </button>
        </div>
      </div>

      {/* Pending HIL Approvals */}
      {pendingApprovals.length > 0 && (
        <div className="bg-amber-500/10 border border-amber-500/30 rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-5 h-5 text-amber-400" />
              <h2 className="text-sm font-bold text-white">
                Waiting for Your HIL Confirmation ({pendingApprovals.length})
              </h2>
            </div>
            <span className="text-[11px] text-amber-300">
              Review generated video, edit title/description, and approve to publish.
            </span>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {pendingApprovals.map((run) => {
              const edit = hilEdits[run.id] || {
                title: run.generated_title || '',
                description: run.generated_description || '',
                hashtags: (run.generated_hashtags || []).join(' '),
              };
              return (
                <div key={run.id} className="bg-[#181818] border border-[#333333] rounded-xl p-4 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-white">{run.pipeline_name}</span>
                    <span className="text-[10px] px-2 py-0.5 rounded bg-amber-500/20 text-amber-300 font-semibold">
                      AWAITING HIL APPROVAL
                    </span>
                  </div>

                  {run.rendered_video_url && (
                    <video
                      src={run.rendered_video_url}
                      controls
                      className="w-full max-h-52 rounded-lg bg-black"
                    />
                  )}

                  <div className="space-y-2">
                    <input
                      type="text"
                      value={edit.title}
                      onChange={(e) =>
                        setHilEdits((prev) => ({ ...prev, [run.id]: { ...edit, title: e.target.value } }))
                      }
                      placeholder="Publish Title"
                      className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-1.5 text-xs text-white"
                    />
                    <textarea
                      rows={2}
                      value={edit.description}
                      onChange={(e) =>
                        setHilEdits((prev) => ({ ...prev, [run.id]: { ...edit, description: e.target.value } }))
                      }
                      placeholder="Video Description"
                      className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-1.5 text-xs text-white"
                    />
                    <input
                      type="text"
                      value={edit.hashtags}
                      onChange={(e) =>
                        setHilEdits((prev) => ({ ...prev, [run.id]: { ...edit, hashtags: e.target.value } }))
                      }
                      placeholder="#AI #OpenSource"
                      className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-1.5 text-[11px] text-[#3EA6FF]"
                    />
                  </div>

                  <div className="flex items-center justify-end gap-2 pt-1">
                    <button
                      onClick={() => handleRejectRun(run.id)}
                      className="yt-btn-secondary text-xs text-[#FF8A8A]"
                    >
                      Reject
                    </button>
                    <button
                      onClick={() => handleApproveRun(run)}
                      disabled={approvingId === run.id}
                      className="yt-btn-primary text-xs flex items-center gap-1.5"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>{approvingId === run.id ? 'Publishing...' : 'Approve & Publish'}</span>
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Current Pipelines */}
      <div className="space-y-3">
        <h2 className="text-sm font-bold text-white uppercase tracking-wider">Current Pipelines ({pipelines.length})</h2>
        {loading ? (
          <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-8 text-center text-xs text-[#AAAAAA]">
            Loading pipelines...
          </div>
        ) : pipelines.length === 0 ? (
          <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-10 text-center space-y-3">
            <Workflow className="w-10 h-10 text-[#AAAAAA] mx-auto opacity-40" />
            <p className="text-sm font-semibold text-white">No video pipelines configured yet</p>
            <p className="text-xs text-[#AAAAAA] max-w-md mx-auto">
              Create your first automated pipeline — e.g. fetch AI daily news &amp; top open-source tools, generate a 2D video, wait for HIL approval or auto-publish to YouTube &amp; Instagram.
            </p>
            <button onClick={() => openCreateModal()} className="yt-btn-primary text-xs">
              + Create Your First Pipeline
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {pipelines.map((p) => (
              <div key={p.id} className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-5 space-y-4">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <h3 className="font-bold text-sm text-white">{p.name}</h3>
                      <span
                        className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                          p.is_enabled ? 'bg-[#2BA640]/20 text-[#2BA640]' : 'bg-zinc-700 text-zinc-400'
                        }`}
                      >
                        {p.is_enabled ? 'ACTIVE' : 'PAUSED'}
                      </span>
                    </div>
                    <p className="text-xs text-[#AAAAAA] mt-1">{p.description || p.data_criteria?.query}</p>
                  </div>

                  <button
                    onClick={() => handleToggleEnabled(p)}
                    className="text-[11px] px-2.5 py-1 rounded-lg bg-[#282828] hover:bg-[#333333] text-white"
                  >
                    {p.is_enabled ? 'Pause' : 'Enable'}
                  </button>
                </div>

                <div className="flex flex-wrap gap-2 text-[11px]">
                  <span className="px-2.5 py-1 rounded-lg bg-[#141414] border border-[#2D2D2D] text-[#CCCCCC] flex items-center gap-1">
                    <Clock className="w-3 h-3 text-[#3EA6FF]" />
                    {p.schedule_type === 'CRON'
                      ? `Cron: ${p.cron_expression}`
                      : p.schedule_type === 'INTERVAL'
                      ? `Every ${p.interval_minutes}m`
                      : 'On-Demand Only'}
                  </span>
                  <span className="px-2.5 py-1 rounded-lg bg-[#141414] border border-[#2D2D2D] text-[#CCCCCC] flex items-center gap-1">
                    {p.approval_mode === 'HIL' ? (
                      <>
                        <ShieldCheck className="w-3 h-3 text-amber-400" /> HIL Confirmation
                      </>
                    ) : (
                      <>
                        <Zap className="w-3 h-3 text-[#2BA640]" /> Auto-Approve
                      </>
                    )}
                  </span>
                  <span className="px-2.5 py-1 rounded-lg bg-[#141414] border border-[#2D2D2D] text-[#CCCCCC]">
                    {p.script_config?.video_format || 'Shorts'} • {p.script_config?.tone || 'Default'}
                  </span>
                </div>

                <div className="flex items-center justify-between pt-2 border-t border-[#2D2D2D]">
                  <div className="flex items-center gap-2">
                    {(p.publish_targets || []).map((t, idx) => (
                      <span
                        key={idx}
                        className="text-[11px] px-2 py-0.5 rounded bg-[#282828] text-white flex items-center gap-1"
                      >
                        {t.platform === 'YouTube' ? (
                          <Youtube className="w-3 h-3 text-[#FF0000]" />
                        ) : (
                          <Instagram className="w-3 h-3 text-pink-400" />
                        )}
                        {t.platform}
                      </span>
                    ))}
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => openCreateModal(p)}
                      className="text-xs px-2.5 py-1.5 rounded-lg bg-[#282828] hover:bg-[#333333] text-[#CCCCCC]"
                    >
                      Edit
                    </button>
                    <button
                      onClick={() => handleDeletePipeline(p.id)}
                      className="p-1.5 rounded-lg bg-[#282828] hover:bg-[#FF0000]/20 text-[#AAAAAA] hover:text-[#FF8A8A]"
                      title="Delete pipeline"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                    <button
                      onClick={() => handleRunNow(p.id)}
                      className="yt-btn-primary text-xs flex items-center gap-1.5"
                    >
                      <Play className="w-3.5 h-3.5" />
                      <span>Run Now</span>
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Recent Runs & Logs */}
      <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-5 space-y-4">
        <div className="flex items-center justify-between border-b border-[#2D2D2D] pb-3">
          <h2 className="text-xs font-bold uppercase tracking-wider text-white">Pipeline Execution History</h2>
          <button onClick={loadAll} className="text-xs text-[#3EA6FF] flex items-center gap-1 hover:underline">
            <RefreshCw className="w-3 h-3" /> Refresh
          </button>
        </div>

        {runs.length === 0 ? (
          <p className="text-xs text-[#AAAAAA] py-6 text-center">No pipeline runs yet. Click "Run Now" on any pipeline to start.</p>
        ) : (
          <div className="space-y-2">
            {runs.slice(0, 12).map((r) => (
              <div
                key={r.id}
                onClick={() => setSelectedRun(r)}
                className="bg-[#242424] hover:bg-[#2A2A2A] cursor-pointer p-3.5 rounded-xl border border-[#333333] flex items-center justify-between gap-4"
              >
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-semibold text-xs text-white truncate">
                      {r.generated_title || r.pipeline_name}
                    </span>
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded ${STATUS_BADGE[r.status] || 'bg-zinc-700 text-zinc-200'}`}>
                      {r.status}
                    </span>
                  </div>
                  <p className="text-[11px] text-[#AAAAAA] mt-0.5 truncate">
                    {r.pipeline_name} • Trigger: {r.trigger_type} • {r.fetched_items?.length || 0} fetched items
                  </p>
                </div>
                <div className="flex items-center gap-2 shrink-0 text-xs text-[#AAAAAA]">
                  <Eye className="w-3.5 h-3.5" />
                  <span>Details</span>
                  <ChevronRight className="w-3.5 h-3.5" />
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Run Details Modal */}
      {selectedRun && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#1F1F1F] border border-[#3F3F3F] rounded-2xl max-w-2xl w-full max-h-[85vh] overflow-y-auto p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-sm text-white">{selectedRun.generated_title || selectedRun.pipeline_name}</h3>
              <button onClick={() => setSelectedRun(null)} className="text-[#AAAAAA] hover:text-white">
                <X className="w-4 h-4" />
              </button>
            </div>

            {selectedRun.rendered_video_url && (
              <video src={selectedRun.rendered_video_url} controls className="w-full max-h-64 rounded-xl bg-black" />
            )}

            {selectedRun.fetched_items?.length > 0 && (
              <div className="space-y-1.5">
                <h4 className="text-xs font-bold text-[#AAAAAA] uppercase">Fetched Data Items</h4>
                <div className="space-y-1 max-h-36 overflow-y-auto">
                  {selectedRun.fetched_items.map((item, idx) => (
                    <div key={idx} className="text-[11px] bg-[#141414] px-3 py-1.5 rounded-lg text-[#DDDDDD]">
                      <span className="text-[#3EA6FF] font-semibold">[{item.source}]</span> {item.title}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {selectedRun.publish_results?.length > 0 && (
              <div className="space-y-1.5">
                <h4 className="text-xs font-bold text-[#AAAAAA] uppercase">Publish Results</h4>
                {selectedRun.publish_results.map((pr, idx) => (
                  <div key={idx} className="text-xs bg-[#141414] px-3 py-2 rounded-lg flex items-center justify-between">
                    <span className="text-white font-semibold">{pr.platform}: {pr.status}</span>
                    <span className="text-[11px] text-[#AAAAAA] truncate max-w-xs">
                      {pr.published_url || pr.message || pr.error}
                    </span>
                  </div>
                ))}
              </div>
            )}

            <div className="space-y-1.5">
              <h4 className="text-xs font-bold text-[#AAAAAA] uppercase">Execution Logs</h4>
              <div className="bg-[#121212] rounded-xl p-3 space-y-1 max-h-40 overflow-y-auto font-mono text-[11px] text-[#CCCCCC]">
                {(selectedRun.logs || []).map((l, i) => (
                  <div key={i}>
                    <span className="text-[#3EA6FF]">[{l.step}]</span> {l.message}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Create / Edit Pipeline Modal (Tabbed Wizard + Vertical Progress) */}
      {showCreateModal && (() => {
        const tabs = [
          {
            idx: 0 as const,
            title: 'Data Fetching',
            desc: 'Topic query & live news/OSS sources',
            done: formName.trim().length > 0 && formQuery.trim().length > 0 && formSources.length > 0,
          },
          {
            idx: 1 as const,
            title: 'Script & Video',
            desc: 'Format, duration, tone & 2D style',
            done: !!formFormat && !!formDuration && !!formTone && !!formStylePreset,
          },
          {
            idx: 2 as const,
            title: 'Schedule & HIL',
            desc: 'Run timing & approval gate',
            done:
              formScheduleType === 'MANUAL' ||
              (formScheduleType === 'CRON' && formCron.trim().length > 0) ||
              (formScheduleType === 'INTERVAL' && formIntervalMins >= 5),
          },
          {
            idx: 3 as const,
            title: 'Publish Targets',
            desc: 'YouTube & Instagram destinations',
            done: targetYouTube || targetInstagram,
          },
        ];
        const completedCount = tabs.filter((t) => t.done).length;
        const progressPct = Math.round((completedCount / tabs.length) * 100);

        return (
          <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
            <div className="bg-[#1F1F1F] border border-[#3F3F3F] rounded-2xl max-w-4xl w-full h-[580px] max-h-[90vh] flex overflow-hidden shadow-2xl">
              {/* Left Panel: Top-Left Tabs + Bottom Vertical Progress Bar */}
              <div className="w-64 shrink-0 bg-[#141414] border-r border-[#2D2D2D] p-5 flex flex-col justify-between">
                <div className="space-y-4">
                  <div className="flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-[#FF0000]" />
                    <h3 className="font-bold text-sm text-white">
                      {editingPipelineId ? 'Edit Pipeline' : 'New Pipeline'}
                    </h3>
                  </div>

                  <nav className="space-y-1.5">
                    {tabs.map((tab) => {
                      const isActive = activeTab === tab.idx;
                      return (
                        <button
                          key={tab.idx}
                          type="button"
                          onClick={() => setActiveTab(tab.idx)}
                          className={`w-full text-left p-2.5 rounded-xl border transition-all flex items-start gap-2.5 ${
                            isActive
                              ? 'bg-[#262626] border-[#FF0000]/60 text-white'
                              : 'bg-transparent border-transparent hover:bg-[#1C1C1C] text-[#AAAAAA]'
                          }`}
                        >
                          <div
                            className={`w-5 h-5 rounded-full text-[10px] font-bold flex items-center justify-center shrink-0 mt-0.5 ${
                              tab.done
                                ? 'bg-[#2BA640] text-white'
                                : isActive
                                ? 'bg-[#FF0000] text-white'
                                : 'bg-[#2A2A2A] text-[#AAAAAA]'
                            }`}
                          >
                            {tab.done ? <CheckCircle2 className="w-3.5 h-3.5" /> : tab.idx + 1}
                          </div>
                          <div className="min-w-0">
                            <div className={`text-xs font-semibold ${isActive ? 'text-white' : 'text-[#CCCCCC]'}`}>
                              {tab.title}
                            </div>
                            <div className="text-[10px] text-[#888888] leading-snug mt-0.5">
                              {tab.desc}
                            </div>
                          </div>
                        </button>
                      );
                    })}
                  </nav>
                </div>

                {/* Bottom Vertical Progress Bar */}
                <div className="pt-4 border-t border-[#262626] flex items-end gap-3.5">
                  <div className="w-3 h-28 rounded-full bg-[#242424] border border-[#333333] overflow-hidden flex flex-col justify-end p-0.5">
                    <div
                      className="w-full rounded-full bg-gradient-to-t from-[#FF0000] via-amber-400 to-[#2BA640] transition-all duration-300"
                      style={{ height: `${progressPct}%` }}
                    />
                  </div>
                  <div className="space-y-1 pb-1">
                    <div className="text-xs font-bold text-white">{progressPct}% Ready</div>
                    <div className="text-[10px] text-[#AAAAAA]">
                      {completedCount} of {tabs.length} tabs completed
                    </div>
                    <div className="flex flex-col gap-1 pt-1">
                      {tabs.map((t) => (
                        <div key={t.idx} className="flex items-center gap-1.5 text-[10px]">
                          <span
                            className={`w-1.5 h-1.5 rounded-full ${
                              t.done ? 'bg-[#2BA640]' : 'bg-[#444444]'
                            }`}
                          />
                          <span className={t.done ? 'text-[#2BA640]' : 'text-[#777777]'}>{t.title}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>

              {/* Right Panel: Active Tab Content */}
              <form onSubmit={handleSavePipeline} className="flex-1 flex flex-col justify-between p-6 overflow-y-auto">
                <div className="space-y-4">
                  <div className="flex items-center justify-between border-b border-[#2D2D2D] pb-3">
                    <div>
                      <h4 className="text-sm font-bold text-white">{tabs[activeTab].title}</h4>
                      <p className="text-[11px] text-[#AAAAAA]">{tabs[activeTab].desc}</p>
                    </div>
                    <button
                      type="button"
                      onClick={() => setShowCreateModal(false)}
                      className="text-[#AAAAAA] hover:text-white"
                    >
                      <X className="w-4 h-4" />
                    </button>
                  </div>

                  {activeTab === 0 && (
                    <div className="space-y-4">
                      <div>
                        <label className="text-[11px] text-[#AAAAAA]">Pipeline Name</label>
                        <input
                          type="text"
                          required
                          value={formName}
                          onChange={(e) => setFormName(e.target.value)}
                          className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
                        />
                      </div>
                      <div>
                        <label className="text-[11px] text-[#AAAAAA]">Topic / Data Fetch Query</label>
                        <input
                          type="text"
                          required
                          value={formQuery}
                          onChange={(e) => setFormQuery(e.target.value)}
                          placeholder="AI daily news and best open source tools"
                          className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
                        />
                      </div>
                      <div>
                        <label className="text-[11px] text-[#AAAAAA]">Short Description</label>
                        <input
                          type="text"
                          value={formDesc}
                          onChange={(e) => setFormDesc(e.target.value)}
                          placeholder="Daily digest of top AI news and open-source tools"
                          className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
                        />
                      </div>
                      <div>
                        <label className="text-[11px] text-[#AAAAAA] block mb-2">Live Data Sources</label>
                        <div className="flex flex-wrap gap-2">
                          {[
                            { id: 'ai_news', label: 'AI & Tech News (HN + Google News)' },
                            { id: 'github_opensource', label: 'Open-Source Tools (GitHub)' },
                            { id: 'youtube_trends', label: 'YouTube Trends' },
                          ].map((s) => (
                            <button
                              type="button"
                              key={s.id}
                              onClick={() => toggleSource(s.id)}
                              className={`text-xs px-3 py-1.5 rounded-lg border ${
                                formSources.includes(s.id)
                                  ? 'bg-[#FF0000]/15 border-[#FF0000] text-white'
                                  : 'bg-[#121212] border-[#383838] text-[#AAAAAA]'
                              }`}
                            >
                              {s.label}
                            </button>
                          ))}
                        </div>
                      </div>
                    </div>
                  )}

                  {activeTab === 1 && (
                    <div className="space-y-4">
                      <div className="grid grid-cols-2 gap-3">
                        <div>
                          <label className="text-[11px] text-[#AAAAAA]">Format</label>
                          <select
                            value={formFormat}
                            onChange={(e) => setFormFormat(e.target.value)}
                            className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-2 text-xs text-white"
                          >
                            <option value="Shorts">Shorts / Reels (9:16)</option>
                            <option value="Long-form">YouTube (16:9)</option>
                          </select>
                        </div>
                        <div>
                          <label className="text-[11px] text-[#AAAAAA]">Duration</label>
                          <select
                            value={formDuration}
                            onChange={(e) => setFormDuration(e.target.value)}
                            className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-2 text-xs text-white"
                          >
                            <option value="60 sec">60 sec</option>
                            <option value="3 min">3 min</option>
                            <option value="5 min">5 min</option>
                            <option value="10 min">10 min</option>
                          </select>
                        </div>
                        <div>
                          <label className="text-[11px] text-[#AAAAAA]">Language</label>
                          <select
                            value={formLanguage}
                            onChange={(e) => setFormLanguage(e.target.value)}
                            className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-2 text-xs text-white"
                          >
                            <option value="en">English</option>
                            <option value="ml">Malayalam</option>
                          </select>
                        </div>
                        <div>
                          <label className="text-[11px] text-[#AAAAAA]">Tone &amp; Story</label>
                          <select
                            value={formTone}
                            onChange={(e) => setFormTone(e.target.value)}
                            className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-2 text-xs text-white"
                          >
                            <option value="High-Energy Fast Paced">High-Energy Fast Paced</option>
                            <option value="Cinematic & Authoritative">Cinematic &amp; Authoritative</option>
                            <option value="Documentary Explainer">Documentary Explainer</option>
                            <option value="Story Mode">Story Mode</option>
                            <option value="Clone">Clone</option>
                          </select>
                        </div>
                      </div>
                      <div>
                        <label className="text-[11px] text-[#AAAAAA]">Visual Style</label>
                        <select
                          value={formStylePreset}
                          onChange={(e) => setFormStylePreset(e.target.value)}
                          className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-2 text-xs text-white"
                        >
                          <option value="swiss-motion">Swiss Motion Graphics (Clean Grid &amp; Kinetic Type)</option>
                          <option value="stick-explainer">Stick Explainer (2D Character)</option>
                          <option value="papermorph">Papermorph Cutout</option>
                          {styles.map((st) => (
                            <option key={st.slug} value={st.slug}>
                              #{st.num} {st.name}
                            </option>
                          ))}
                        </select>
                      </div>
                      <div>
                        <label className="text-[11px] text-[#AAAAAA]">Custom Script Instructions</label>
                        <textarea
                          rows={2}
                          value={formCustomInstructions}
                          onChange={(e) => setFormCustomInstructions(e.target.value)}
                          className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
                        />
                      </div>
                    </div>
                  )}

                  {activeTab === 2 && (
                    <div className="space-y-4">
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                        <div>
                          <label className="text-[11px] text-[#AAAAAA]">Schedule Mode</label>
                          <select
                            value={formScheduleType}
                            onChange={(e) => setFormScheduleType(e.target.value as any)}
                            className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-2 text-xs text-white"
                          >
                            <option value="CRON">Daily / Cron Schedule</option>
                            <option value="INTERVAL">Repeat Interval (Minutes)</option>
                            <option value="MANUAL">On-Demand Only</option>
                          </select>
                        </div>
                        {formScheduleType === 'CRON' && (
                          <div>
                            <label className="text-[11px] text-[#AAAAAA]">Cron Expression (e.g. 0 9 * * *)</label>
                            <input
                              type="text"
                              value={formCron}
                              onChange={(e) => setFormCron(e.target.value)}
                              className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white font-mono"
                            />
                          </div>
                        )}
                        {formScheduleType === 'INTERVAL' && (
                          <div>
                            <label className="text-[11px] text-[#AAAAAA]">Interval (Minutes)</label>
                            <input
                              type="number"
                              min={5}
                              value={formIntervalMins}
                              onChange={(e) => setFormIntervalMins(Number(e.target.value))}
                              className="w-full mt-1 bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
                            />
                          </div>
                        )}
                      </div>

                      <div className="space-y-2">
                        <label className="text-[11px] text-[#AAAAAA]">Videos Per Run (Daily Batch)</label>
                        <select
                          value={formVideosPerRun}
                          onChange={(e) => setFormVideosPerRun(Number(e.target.value))}
                          className="w-full bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-2 text-xs text-white"
                        >
                          <option value={1}>1 Video per trigger</option>
                          <option value={2}>2 Videos per trigger (Publish 2x/day)</option>
                          <option value={3}>3 Videos per trigger</option>
                        </select>
                      </div>

                      <div className="space-y-2">
                        <label className="text-[11px] text-[#AAAAAA]">Approval Gate</label>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                          <button
                            type="button"
                            onClick={() => setFormApprovalMode('HIL')}
                            className={`p-3.5 rounded-xl border text-left ${
                              formApprovalMode === 'HIL'
                                ? 'bg-amber-500/10 border-amber-500/50 text-white'
                                : 'bg-[#121212] border-[#333333] text-[#AAAAAA]'
                            }`}
                          >
                            <div className="text-xs font-bold flex items-center gap-1.5">
                              <ShieldCheck className="w-3.5 h-3.5 text-amber-400" />
                              Human-in-the-Loop (HIL)
                            </div>
                            <p className="text-[10px] mt-1 opacity-80">
                              Wait for your confirmation before publishing.
                            </p>
                          </button>
                          <button
                            type="button"
                            onClick={() => setFormApprovalMode('AUTO_APPROVE')}
                            className={`p-3.5 rounded-xl border text-left ${
                              formApprovalMode === 'AUTO_APPROVE'
                                ? 'bg-[#2BA640]/10 border-[#2BA640]/50 text-white'
                                : 'bg-[#121212] border-[#333333] text-[#AAAAAA]'
                            }`}
                          >
                            <div className="text-xs font-bold flex items-center gap-1.5">
                              <Zap className="w-3.5 h-3.5 text-[#2BA640]" />
                              Auto-Approve &amp; Publish
                            </div>
                            <p className="text-[10px] mt-1 opacity-80">
                              Automatically push with generated title &amp; description.
                            </p>
                          </button>
                        </div>
                      </div>
                    </div>
                  )}

                  {activeTab === 3 && (
                    <div className="space-y-4">
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                        <div className={`p-4 rounded-xl border ${targetYouTube ? 'border-[#FF0000]/60 bg-[#FF0000]/5' : 'border-[#333333] bg-[#121212]'}`}>
                          <label className="flex items-center gap-2 text-xs font-bold text-white cursor-pointer">
                            <input type="checkbox" checked={targetYouTube} onChange={(e) => setTargetYouTube(e.target.checked)} />
                            <Youtube className="w-4 h-4 text-[#FF0000]" />
                            <span>YouTube</span>
                          </label>
                          {targetYouTube && (
                            <div className="mt-3 space-y-2">
                              <select
                                value={ytPrivacy}
                                onChange={(e) => setYtPrivacy(e.target.value)}
                                className="w-full bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-1.5 text-xs text-white"
                              >
                                <option value="private">Privacy: Private</option>
                                <option value="unlisted">Privacy: Unlisted</option>
                                <option value="public">Privacy: Public</option>
                              </select>
                              <select
                                value={ytConnectionId}
                                onChange={(e) => setYtConnectionId(e.target.value)}
                                className="w-full bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-1.5 text-xs text-white"
                              >
                                <option value="">Default / Dry-Run if unconnected</option>
                                {connections.filter((c) => c.platform === 'YouTube').map((c) => (
                                  <option key={c.id} value={c.id}>{c.account_name}</option>
                                ))}
                              </select>
                            </div>
                          )}
                        </div>

                        <div className={`p-4 rounded-xl border ${targetInstagram ? 'border-pink-500/60 bg-pink-500/5' : 'border-[#333333] bg-[#121212]'}`}>
                          <label className="flex items-center gap-2 text-xs font-bold text-white cursor-pointer">
                            <input type="checkbox" checked={targetInstagram} onChange={(e) => setTargetInstagram(e.target.checked)} />
                            <Instagram className="w-4 h-4 text-pink-400" />
                            <span>Instagram Reels</span>
                          </label>
                          {targetInstagram && (
                            <div className="mt-3">
                              <select
                                value={igConnectionId}
                                onChange={(e) => setIgConnectionId(e.target.value)}
                                className="w-full bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-1.5 text-xs text-white"
                              >
                                <option value="">Default / Dry-Run if unconnected</option>
                                {connections.filter((c) => c.platform === 'Instagram').map((c) => (
                                  <option key={c.id} value={c.id}>{c.account_name}</option>
                                ))}
                              </select>
                            </div>
                          )}
                        </div>
                      </div>
                      <p className="text-[11px] text-[#AAAAAA]">
                        YouTube uses OAuth2 resumable upload and Instagram uses Meta Graph API Reels upload. Connect accounts anytime via &ldquo;Connect YouTube / Instagram&rdquo;.
                      </p>
                    </div>
                  )}
                </div>

                {/* Modal Footer Navigation */}
                <div className="flex items-center justify-between pt-4 border-t border-[#2D2D2D]">
                  <button
                    type="button"
                    onClick={() => (activeTab > 0 ? setActiveTab((activeTab - 1) as any) : setShowCreateModal(false))}
                    className="yt-btn-secondary text-xs"
                  >
                    {activeTab > 0 ? 'Back' : 'Cancel'}
                  </button>
                  <div className="flex items-center gap-2">
                    {activeTab < 3 ? (
                      <button
                        type="button"
                        onClick={() => setActiveTab((activeTab + 1) as any)}
                        className="yt-btn-primary text-xs"
                      >
                        Next Step
                      </button>
                    ) : (
                      <button type="submit" disabled={savingPipeline} className="yt-btn-primary text-xs">
                        {savingPipeline ? 'Saving...' : editingPipelineId ? 'Save Changes' : 'Create Pipeline'}
                      </button>
                    )}
                  </div>
                </div>
              </form>
            </div>
          </div>
        );
      })()}

      {/* Platform Connections Modal */}
      {showConnModal && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#1F1F1F] border border-[#3F3F3F] rounded-2xl max-w-lg w-full p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-sm text-white">Connect YouTube &amp; Instagram Accounts</h3>
              <button onClick={() => setShowConnModal(false)} className="text-[#AAAAAA] hover:text-white">
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="flex gap-2">
              {(['YouTube', 'Instagram'] as const).map((plat) => (
                <button
                  key={plat}
                  type="button"
                  onClick={() => {
                    setConnPlatform(plat);
                    setConnTestMsg(null);
                  }}
                  className={`flex-1 py-2 rounded-xl text-xs font-bold border ${
                    connPlatform === plat
                      ? 'bg-[#FF0000]/15 border-[#FF0000] text-white'
                      : 'bg-[#141414] border-[#333333] text-[#AAAAAA]'
                  }`}
                >
                  {plat}
                </button>
              ))}
            </div>

            <form onSubmit={handleSaveConnection} className="space-y-3">
              <input
                type="text"
                value={connName}
                onChange={(e) => setConnName(e.target.value)}
                placeholder={`Account Label (e.g. My ${connPlatform} Channel)`}
                className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
              />

              {connPlatform === 'YouTube' ? (
                <>
                  <input
                    type="text"
                    required
                    value={ytClientId}
                    onChange={(e) => setYtClientId(e.target.value)}
                    placeholder="Google OAuth Client ID"
                    className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
                  />
                  <input
                    type="password"
                    required
                    value={ytClientSecret}
                    onChange={(e) => setYtClientSecret(e.target.value)}
                    placeholder="Google OAuth Client Secret"
                    className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
                  />
                  <input
                    type="password"
                    required
                    value={ytRefreshToken}
                    onChange={(e) => setYtRefreshToken(e.target.value)}
                    placeholder="Google OAuth Refresh Token (youtube.upload scope)"
                    className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
                  />
                </>
              ) : (
                <>
                  <input
                    type="text"
                    required
                    value={igUserId}
                    onChange={(e) => setIgUserId(e.target.value)}
                    placeholder="Instagram Business/Creator User ID"
                    className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
                  />
                  <input
                    type="password"
                    required
                    value={igAccessToken}
                    onChange={(e) => setIgAccessToken(e.target.value)}
                    placeholder="Meta Graph Long-Lived Access Token (instagram_content_publish)"
                    className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
                  />
                </>
              )}

              {connTestMsg && (
                <div
                  className={`text-xs px-3 py-2 rounded-lg ${
                    connTestMsg.ok ? 'bg-[#2BA640]/15 text-[#2BA640]' : 'bg-[#FF0000]/15 text-[#FF8A8A]'
                  }`}
                >
                  {connTestMsg.text}
                </div>
              )}

              <div className="flex justify-between pt-1">
                <button
                  type="button"
                  onClick={handleTestConnection}
                  disabled={testingConn}
                  className="yt-btn-secondary text-xs"
                >
                  {testingConn ? 'Testing...' : 'Test Connection'}
                </button>
                <button type="submit" className="yt-btn-primary text-xs">
                  Save Connection
                </button>
              </div>
            </form>

            {connections.length > 0 && (
              <div className="border-t border-[#2D2D2D] pt-3 space-y-1.5">
                <h4 className="text-[11px] font-bold text-[#AAAAAA] uppercase">Saved Accounts</h4>
                {connections.map((c) => (
                  <div key={c.id} className="flex items-center justify-between text-xs bg-[#141414] px-3 py-2 rounded-lg">
                    <span className="text-white">
                      <strong>{c.platform}</strong> — {c.account_name}
                    </span>
                    <button
                      onClick={async () => {
                        await api.deletePlatformConnection(c.id);
                        loadAll();
                      }}
                      className="text-[#AAAAAA] hover:text-[#FF8A8A]"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
