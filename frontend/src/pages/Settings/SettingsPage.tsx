import React, { useEffect, useMemo, useState } from 'react';
import {
  Settings, Database, CheckCircle2, FileCode2, Search, RotateCcw,
  Save, Plus, Eye, Edit3, Bell, BellRing, Sparkles, Trash2, X
} from 'lucide-react';
import { api } from '../../services/api';
import { PromptProfile } from '../../types';

const renderSimpleMarkdown = (md: string) => {
  const lines = (md || '').split('\n');
  return lines.map((line, idx) => {
    const trimmed = line.trim();
    if (trimmed.startsWith('# ')) {
      return <h1 key={idx} className="text-base font-bold text-white mt-3 mb-1">{trimmed.slice(2)}</h1>;
    }
    if (trimmed.startsWith('## ')) {
      return <h2 key={idx} className="text-xs font-bold uppercase tracking-wider text-[#3EA6FF] mt-3 mb-1">{trimmed.slice(3)}</h2>;
    }
    if (trimmed.startsWith('- ') || /^\d+\.\s/.test(trimmed)) {
      return (
        <div key={idx} className="text-xs text-[#DDDDDD] pl-3 py-0.5 flex items-start gap-2">
          <span className="text-[#FF4E45] font-bold">•</span>
          <span>{trimmed.replace(/^(-|\d+\.)\s+/, '').replace(/\*\*(.*?)\*\*/g, '$1')}</span>
        </div>
      );
    }
    if (!trimmed) return <div key={idx} className="h-2" />;
    return <p key={idx} className="text-xs text-[#CCCCCC] leading-relaxed">{trimmed.replace(/\*\*(.*?)\*\*/g, '$1')}</p>;
  });
};

export const SettingsPage: React.FC = () => {
  const [activeSection, setActiveSection] = useState<'prompts' | 'notifications' | 'system'>('prompts');

  // Prompt Control Center State
  const [prompts, setPrompts] = useState<PromptProfile[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedPrompt, setSelectedPrompt] = useState<PromptProfile | null>(null);
  const [draftTemplate, setDraftTemplate] = useState('');
  const [editorMode, setEditorMode] = useState<'edit' | 'preview'>('edit');
  const [savingPrompt, setSavingPrompt] = useState(false);
  const [saveToast, setSaveToast] = useState<string | null>(null);

  // New Custom Prompt Modal
  const [showNewModal, setShowNewModal] = useState(false);
  const [newName, setNewName] = useState('');
  const [newCategory, setNewCategory] = useState('Presentation Styles');
  const [newDesc, setNewDesc] = useState('');
  const [newTemplate, setNewTemplate] = useState('# Custom Prompt\n\nWrite instructions using Markdown and {topic} variables.');

  // Desktop Notification Settings
  const [notifPermission, setNotifPermission] = useState<string>(
    typeof window !== 'undefined' && 'Notification' in window ? Notification.permission : 'unsupported'
  );
  const [desktopEnabled, setDesktopEnabled] = useState<boolean>(
    typeof window !== 'undefined' ? localStorage.getItem('desktop_notifications_enabled') !== 'false' : true
  );

  const loadPrompts = async () => {
    try {
      const data = await api.getPrompts();
      setPrompts(data);
      if (data.length > 0 && !selectedPrompt) {
        setSelectedPrompt(data[0]);
        setDraftTemplate(data[0].template);
      } else if (selectedPrompt) {
        const refreshed = data.find((p) => p.id === selectedPrompt.id);
        if (refreshed) {
          setSelectedPrompt(refreshed);
          setDraftTemplate(refreshed.template);
        }
      }
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    loadPrompts();
  }, []);

  const categories = useMemo(() => {
    const counts: Record<string, number> = { All: prompts.length };
    for (const p of prompts) {
      counts[p.category] = (counts[p.category] || 0) + 1;
    }
    return Object.entries(counts);
  }, [prompts]);

  const filteredPrompts = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return prompts.filter((p) => {
      if (selectedCategory !== 'All' && p.category !== selectedCategory) return false;
      if (!q) return true;
      return (
        p.name.toLowerCase().includes(q) ||
        (p.prompt_key || '').toLowerCase().includes(q) ||
        p.category.toLowerCase().includes(q) ||
        (p.description || '').toLowerCase().includes(q) ||
        p.template.toLowerCase().includes(q)
      );
    });
  }, [prompts, selectedCategory, searchQuery]);

  const handleSelectPrompt = (p: PromptProfile) => {
    setSelectedPrompt(p);
    setDraftTemplate(p.template);
    setSaveToast(null);
  };

  const handleSavePrompt = async () => {
    if (!selectedPrompt) return;
    setSavingPrompt(true);
    try {
      const updated = await api.updatePrompt(selectedPrompt.id, { template: draftTemplate });
      setPrompts((prev) => prev.map((p) => (p.id === updated.id ? updated : p)));
      setSelectedPrompt(updated);
      setSaveToast('Markdown prompt saved and active immediately.');
      setTimeout(() => setSaveToast(null), 3000);
    } catch (e) {
      console.error(e);
    } finally {
      setSavingPrompt(false);
    }
  };

  const handleResetPrompt = async () => {
    if (!selectedPrompt) return;
    setSavingPrompt(true);
    try {
      const reset = await api.resetPrompt(selectedPrompt.id);
      setPrompts((prev) => prev.map((p) => (p.id === reset.id ? reset : p)));
      setSelectedPrompt(reset);
      setDraftTemplate(reset.template);
      setSaveToast('Restored default Markdown template.');
      setTimeout(() => setSaveToast(null), 3000);
    } catch (e) {
      console.error(e);
    } finally {
      setSavingPrompt(false);
    }
  };

  const handleCreateCustomPrompt = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const created = await api.createPrompt({
        name: newName,
        category: newCategory,
        description: newDesc,
        template: newTemplate,
        variables: Array.from(new Set((newTemplate.match(/\{([a-zA-Z0-9_]+)\}/g) || []).map((v) => v.slice(1, -1)))),
      });
      setPrompts((prev) => [...prev, created]);
      setSelectedPrompt(created);
      setDraftTemplate(created.template);
      setShowNewModal(false);
      setNewName('');
      setNewDesc('');
    } catch (e) {
      console.error(e);
    }
  };

  const handleEnableDesktopNotifications = async () => {
    if (!('Notification' in window)) return;
    const perm = await Notification.requestPermission();
    setNotifPermission(perm);
    if (perm === 'granted') {
      localStorage.setItem('desktop_notifications_enabled', 'true');
      setDesktopEnabled(true);
      new Notification('Creator Studio Notifications Enabled', {
        body: 'You will receive persistent desktop alerts when videos finish rendering or need HIL approval.',
        requireInteraction: true,
      });
    }
  };

  const handleTestNotification = () => {
    if ('Notification' in window && Notification.permission === 'granted') {
      new Notification('Video Ready for Confirmation', {
        body: 'Example alert: Click to review and confirm your generated video.',
        requireInteraction: true,
      });
    } else {
      handleEnableDesktopNotifications();
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Studio System Settings</h1>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Control all AI Markdown prompts by category, configure persistent desktop notifications, and inspect storage health.
          </p>
        </div>

        <div className="flex items-center gap-2 bg-[#181818] p-1 rounded-xl border border-[#2D2D2D]">
          {[
            { id: 'prompts', label: 'Prompt Control (Markdown)', icon: FileCode2 },
            { id: 'notifications', label: 'Desktop Notifications', icon: BellRing },
            { id: 'system', label: 'System & Storage', icon: Database },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveSection(tab.id as any)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 transition-all ${
                activeSection === tab.id ? 'bg-[#FF0000] text-white shadow' : 'text-[#AAAAAA] hover:text-white'
              }`}
            >
              <tab.icon className="w-3.5 h-3.5" />
              <span>{tab.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* SECTION 1: MARKDOWN PROMPT CONTROL CENTER */}
      {activeSection === 'prompts' && (
        <div className="space-y-4">
          {/* Search + Category Filter Bar */}
          <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-4 space-y-3">
            <div className="flex flex-col sm:flex-row gap-3 items-center justify-between">
              <div className="relative flex-1 w-full">
                <Search className="w-4 h-4 text-[#717171] absolute left-3 top-2.5" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search prompts by category, name, key, or Markdown content..."
                  className="w-full bg-[#121212] border border-[#383838] rounded-xl pl-9 pr-3 py-2 text-xs text-white placeholder-[#717171] focus:outline-none focus:border-[#3EA6FF]"
                />
              </div>
              <button
                onClick={() => setShowNewModal(true)}
                className="yt-btn-primary text-xs flex items-center gap-1.5 shrink-0"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>New Custom Prompt</span>
              </button>
            </div>

            <div className="flex flex-wrap gap-1.5">
              {categories.map(([cat, count]) => (
                <button
                  key={cat}
                  onClick={() => setSelectedCategory(cat)}
                  className={`text-[11px] px-3 py-1 rounded-full border transition-all ${
                    selectedCategory === cat
                      ? 'bg-[#FF0000]/20 border-[#FF0000] text-white font-semibold'
                      : 'bg-[#141414] border-[#303030] text-[#AAAAAA] hover:text-white'
                  }`}
                >
                  {cat} ({count})
                </button>
              ))}
            </div>
          </div>

          {/* Two-Pane Prompt List & Markdown Editor */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
            {/* Left List */}
            <div className="lg:col-span-4 bg-[#1F1F1F] border border-[#333333] rounded-2xl p-3 space-y-1.5 max-h-[620px] overflow-y-auto">
              {filteredPrompts.length === 0 ? (
                <p className="text-xs text-[#AAAAAA] text-center py-8">No prompts match your search.</p>
              ) : (
                filteredPrompts.map((p) => {
                  const isSel = selectedPrompt?.id === p.id;
                  return (
                    <button
                      key={p.id}
                      onClick={() => handleSelectPrompt(p)}
                      className={`w-full text-left p-3 rounded-xl border transition-all ${
                        isSel
                          ? 'bg-[#282828] border-[#FF0000]/70 text-white'
                          : 'bg-[#171717] border-transparent hover:border-[#383838] text-[#CCCCCC]'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-[10px] font-bold uppercase text-[#FF4E45]">{p.category}</span>
                        {p.is_customized && (
                          <span className="text-[9px] px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 font-bold">
                            CUSTOMIZED
                          </span>
                        )}
                      </div>
                      <div className="text-xs font-bold text-white mt-0.5">{p.name}</div>
                      {p.prompt_key && (
                        <div className="text-[10px] font-mono text-[#717171] mt-0.5">{p.prompt_key}</div>
                      )}
                    </button>
                  );
                })
              )}
            </div>

            {/* Right Markdown Editor */}
            <div className="lg:col-span-8 bg-[#1F1F1F] border border-[#333333] rounded-2xl p-5 space-y-4">
              {selectedPrompt ? (
                <>
                  <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3 border-b border-[#2D2D2D] pb-3">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded bg-[#FF0000]/15 text-[#FF4E45]">
                          {selectedPrompt.category}
                        </span>
                        {selectedPrompt.prompt_key && (
                          <span className="text-[10px] font-mono text-[#888888]">{selectedPrompt.prompt_key}</span>
                        )}
                      </div>
                      <h3 className="text-base font-bold text-white mt-1">{selectedPrompt.name}</h3>
                      {selectedPrompt.description && (
                        <p className="text-xs text-[#AAAAAA] mt-0.5">{selectedPrompt.description}</p>
                      )}
                    </div>

                    <div className="flex items-center gap-1.5 shrink-0">
                      <button
                        onClick={() => setEditorMode('edit')}
                        className={`px-2.5 py-1 rounded-lg text-xs flex items-center gap-1 ${
                          editorMode === 'edit' ? 'bg-[#3EA6FF]/20 text-[#3EA6FF]' : 'bg-[#141414] text-[#AAAAAA]'
                        }`}
                      >
                        <Edit3 className="w-3.5 h-3.5" /> Edit Markdown
                      </button>
                      <button
                        onClick={() => setEditorMode('preview')}
                        className={`px-2.5 py-1 rounded-lg text-xs flex items-center gap-1 ${
                          editorMode === 'preview' ? 'bg-[#3EA6FF]/20 text-[#3EA6FF]' : 'bg-[#141414] text-[#AAAAAA]'
                        }`}
                      >
                        <Eye className="w-3.5 h-3.5" /> Preview
                      </button>
                    </div>
                  </div>

                  {/* Variable Chips */}
                  {selectedPrompt.variables?.length > 0 && (
                    <div className="flex flex-wrap items-center gap-1.5">
                      <span className="text-[10px] font-bold uppercase text-[#888888] mr-1">Variables:</span>
                      {selectedPrompt.variables.map((v) => (
                        <button
                          key={v}
                          type="button"
                          onClick={() => setDraftTemplate((prev) => `${prev}{${v}}`)}
                          title={`Click to append {${v}}`}
                          className="text-[10px] font-mono px-2 py-0.5 rounded bg-[#141414] border border-[#333333] text-[#3EA6FF] hover:border-[#3EA6FF]"
                        >
                          {`{${v}}`}
                        </button>
                      ))}
                    </div>
                  )}

                  {editorMode === 'edit' ? (
                    <textarea
                      rows={16}
                      value={draftTemplate}
                      onChange={(e) => setDraftTemplate(e.target.value)}
                      className="w-full bg-[#121212] border border-[#383838] rounded-xl p-4 font-mono text-xs text-[#E8E8E8] leading-relaxed focus:outline-none focus:border-[#3EA6FF]"
                    />
                  ) : (
                    <div className="bg-[#121212] border border-[#383838] rounded-xl p-4 min-h-[340px] max-h-[420px] overflow-y-auto">
                      {renderSimpleMarkdown(draftTemplate)}
                    </div>
                  )}

                  {saveToast && (
                    <div className="text-xs text-[#2BA640] bg-[#2BA640]/10 border border-[#2BA640]/30 px-3 py-2 rounded-lg flex items-center gap-2">
                      <CheckCircle2 className="w-4 h-4" />
                      <span>{saveToast}</span>
                    </div>
                  )}

                  <div className="flex items-center justify-between pt-1">
                    <div className="flex items-center gap-2">
                      {selectedPrompt.default_template && (
                        <button
                          type="button"
                          onClick={handleResetPrompt}
                          disabled={savingPrompt}
                          className="yt-btn-secondary text-xs flex items-center gap-1.5"
                        >
                          <RotateCcw className="w-3.5 h-3.5" />
                          <span>Reset to Default</span>
                        </button>
                      )}
                      {!selectedPrompt.is_default && (
                        <button
                          type="button"
                          onClick={async () => {
                            await api.deletePrompt(selectedPrompt.id);
                            setSelectedPrompt(null);
                            loadPrompts();
                          }}
                          className="yt-btn-secondary text-xs text-[#FF8A8A] flex items-center gap-1"
                        >
                          <Trash2 className="w-3.5 h-3.5" /> Delete
                        </button>
                      )}
                    </div>

                    <button
                      type="button"
                      onClick={handleSavePrompt}
                      disabled={savingPrompt}
                      className="yt-btn-primary text-xs flex items-center gap-1.5"
                    >
                      <Save className="w-3.5 h-3.5" />
                      <span>{savingPrompt ? 'Saving...' : 'Save Markdown Prompt'}</span>
                    </button>
                  </div>
                </>
              ) : (
                <div className="py-16 text-center text-xs text-[#AAAAAA]">
                  Select a prompt on the left to view or edit its Markdown template.
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* SECTION 2: DESKTOP NOTIFICATIONS */}
      {activeSection === 'notifications' && (
        <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-6 space-y-5 max-w-3xl">
          <div className="flex items-center space-x-2 border-b border-[#2D2D2D] pb-3">
            <Bell className="w-4 h-4 text-[#FF0000]" />
            <h3 className="font-bold text-xs uppercase tracking-wider text-white">Desktop Push Notifications &amp; Confirmation</h3>
          </div>

          <div className="bg-[#161616] border border-[#2D2D2D] rounded-xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h4 className="text-sm font-bold text-white">Persistent Desktop Alerts</h4>
              <p className="text-xs text-[#AAAAAA] mt-1">
                Pushes an OS desktop notification with confirmation (`requireInteraction`) whenever a video finishes rendering, a script finishes, or a pipeline awaits HIL approval.
              </p>
              <p className="text-[11px] mt-2 text-[#3EA6FF]">
                Browser Permission Status: <strong className="uppercase">{notifPermission}</strong>
              </p>
            </div>
            <div className="flex items-center gap-2 shrink-0">
              {notifPermission !== 'granted' ? (
                <button onClick={handleEnableDesktopNotifications} className="yt-btn-primary text-xs">
                  Enable Desktop Alerts
                </button>
              ) : (
                <button
                  onClick={() => {
                    const next = !desktopEnabled;
                    setDesktopEnabled(next);
                    localStorage.setItem('desktop_notifications_enabled', String(next));
                  }}
                  className={`text-xs px-3 py-2 rounded-xl font-semibold ${
                    desktopEnabled ? 'bg-[#2BA640]/20 text-[#2BA640] border border-[#2BA640]/40' : 'bg-[#282828] text-[#AAAAAA]'
                  }`}
                >
                  {desktopEnabled ? 'Enabled' : 'Paused'}
                </button>
              )}
              <button onClick={handleTestNotification} className="yt-btn-secondary text-xs">
                Send Test Alert
              </button>
            </div>
          </div>
        </div>
      )}

      {/* SECTION 3: SYSTEM & STORAGE */}
      {activeSection === 'system' && (
        <div className="bg-[#1F1F1F] border border-[#333333] rounded-2xl p-6 space-y-6 max-w-4xl">
          <div className="flex items-center space-x-2 border-b border-[#2D2D2D] pb-3">
            <Database className="w-4 h-4 text-[#FF0000]" />
            <h3 className="font-bold text-xs uppercase tracking-wider text-white">Storage &amp; Engine Architecture</h3>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
            <div className="bg-[#242424] p-4 rounded-xl border border-[#383838] space-y-1">
              <span className="text-[10px] uppercase font-bold text-[#AAAAAA]">Database Engine</span>
              <h4 className="text-sm font-bold text-white flex items-center space-x-1.5">
                <span>SQLite 3 (WAL Mode Active)</span>
                <CheckCircle2 className="w-3.5 h-3.5 text-[#2BA640]" />
              </h4>
              <p className="text-[11px] text-[#AAAAAA]">Foreign key enforcement enabled. Ready for PostgreSQL migration.</p>
            </div>

            <div className="bg-[#242424] p-4 rounded-xl border border-[#383838] space-y-1">
              <span className="text-[10px] uppercase font-bold text-[#AAAAAA]">Video Render Engine</span>
              <h4 className="text-sm font-bold text-white flex items-center space-x-1.5">
                <span>FFmpeg 9.0 Essentials</span>
                <CheckCircle2 className="w-3.5 h-3.5 text-[#2BA640]" />
              </h4>
              <p className="text-[11px] text-[#AAAAAA]">Hardware-accelerated H.264 &amp; AAC stereo composition pipeline.</p>
            </div>
          </div>

          <div className="space-y-3 pt-2">
            <h4 className="font-bold text-xs uppercase tracking-wider text-white">Media Directory Paths</h4>
            <div className="space-y-2 text-xs font-mono">
              <div className="bg-[#151515] p-3 rounded-xl border border-[#2B2B2B] flex justify-between">
                <span className="text-[#AAAAAA]">Storage Root:</span>
                <span className="text-white">./storage</span>
              </div>
              <div className="bg-[#151515] p-3 rounded-xl border border-[#2B2B2B] flex justify-between">
                <span className="text-[#AAAAAA]">Rendered Exports:</span>
                <span className="text-white">./storage/exports</span>
              </div>
              <div className="bg-[#151515] p-3 rounded-xl border border-[#2B2B2B] flex justify-between">
                <span className="text-[#AAAAAA]">Scene Media:</span>
                <span className="text-white">./storage/media</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* New Custom Prompt Modal */}
      {showNewModal && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-[#1F1F1F] border border-[#3F3F3F] rounded-2xl max-w-lg w-full p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-sm text-white flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-[#FF0000]" />
                <span>Create Custom Markdown Prompt</span>
              </h3>
              <button onClick={() => setShowNewModal(false)} className="text-[#AAAAAA] hover:text-white">
                <X className="w-4 h-4" />
              </button>
            </div>
            <form onSubmit={handleCreateCustomPrompt} className="space-y-3">
              <input
                type="text"
                required
                value={newName}
                onChange={(e) => setNewName(e.target.value)}
                placeholder="Prompt Name"
                className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
              />
              <select
                value={newCategory}
                onChange={(e) => setNewCategory(e.target.value)}
                className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
              >
                <option value="Presentation Styles">Presentation Styles</option>
                <option value="Hook Making">Hook Making</option>
                <option value="Tone & Story Modes">Tone &amp; Story Modes</option>
                <option value="Script Generation">Script Generation</option>
                <option value="Visual & Scene Direction">Visual &amp; Scene Direction</option>
                <option value="Trend & Idea Intelligence">Trend &amp; Idea Intelligence</option>
              </select>
              <input
                type="text"
                value={newDesc}
                onChange={(e) => setNewDesc(e.target.value)}
                placeholder="Short description"
                className="w-full bg-[#121212] border border-[#383838] rounded-lg px-3 py-2 text-xs text-white"
              />
              <textarea
                rows={7}
                required
                value={newTemplate}
                onChange={(e) => setNewTemplate(e.target.value)}
                className="w-full bg-[#121212] border border-[#383838] rounded-lg p-3 font-mono text-xs text-white"
              />
              <div className="flex justify-end gap-2">
                <button type="button" onClick={() => setShowNewModal(false)} className="yt-btn-secondary text-xs">
                  Cancel
                </button>
                <button type="submit" className="yt-btn-primary text-xs">
                  Create Prompt
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
