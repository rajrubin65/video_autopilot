import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { ProviderHealth, ModelInfo } from '../../types';
import {
  Cpu, Terminal, Sparkles, Zap, CheckCircle2,
  RefreshCw, Key, ShieldCheck, ArrowRight, Activity,
  Check, Layers, ExternalLink
} from 'lucide-react';

export const ProvidersPage: React.FC = () => {
  const [healthMap, setHealthMap] = useState<Record<string, ProviderHealth>>({});
  const [activeProvider, setActiveProvider] = useState<string>('antigravity_cli');
  const [activeModelsMap, setActiveModelsMap] = useState<Record<string, string>>({});
  const [modelsMap, setModelsMap] = useState<Record<string, ModelInfo[]>>({});
  const [testingKey, setTestingKey] = useState<string | null>(null);
  const [fetchingModelsKey, setFetchingModelsKey] = useState<string | null>(null);
  const [geminiKey, setGeminiKey] = useState('');
  const [grokKey, setGrokKey] = useState('');
  const [savedNotice, setSavedNotice] = useState<string | null>(null);

  const fetchStatus = async () => {
    try {
      const [health, active, models] = await Promise.all([
        api.getProvidersHealth(),
        api.getActiveProvider(),
        api.getProviderModels()
      ]);
      setHealthMap(health);
      if (active?.active_llm_provider) {
        setActiveProvider(active.active_llm_provider);
      }
      if (active?.active_models) {
        setActiveModelsMap(active.active_models);
      }
      if (models) {
        setModelsMap(models);
      }
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  const handleTest = async (key: string) => {
    setTestingKey(key);
    try {
      const res = await api.testProviderConnectivity(key);
      setHealthMap((prev) => ({ ...prev, [key]: res }));
      // Also refresh live models for this provider
      await handleFetchModelsForProvider(key);
    } catch (e) {
      console.error(e);
    } finally {
      setTestingKey(null);
    }
  };

  const handleFetchModelsForProvider = async (key: string) => {
    setFetchingModelsKey(key);
    try {
      const models = await api.getProviderModels(key);
      if (Array.isArray(models)) {
        setModelsMap((prev) => ({ ...prev, [key]: models }));
      }
    } catch (e) {
      console.error(e);
    } finally {
      setFetchingModelsKey(null);
    }
  };

  const handleSetActive = async (key: string) => {
    try {
      await api.setActiveProvider(key);
      setActiveProvider(key);
      setSavedNotice(`Switched default LLM provider to ${key.toUpperCase()}`);
      setTimeout(() => setSavedNotice(null), 3500);
    } catch (e) {
      console.error(e);
    }
  };

  const handleSelectModel = async (providerKey: string, modelId: string) => {
    try {
      await api.setActiveModel(providerKey, modelId);
      setActiveModelsMap((prev) => ({ ...prev, [providerKey]: modelId }));
      setSavedNotice(`Active model for ${providerKey.toUpperCase()} set to: ${modelId}`);
      setTimeout(() => setSavedNotice(null), 3500);
    } catch (e) {
      console.error(e);
    }
  };

  const handleSaveKey = async (provider: string, keyVal: string) => {
    try {
      await api.configureProvider(provider, keyVal);
      setSavedNotice(`Saved API Key for ${provider.toUpperCase()}`);
      setTimeout(() => setSavedNotice(null), 3500);
      handleTest(provider);
    } catch (e) {
      console.error(e);
    }
  };

  const providersList = [
    {
      id: 'antigravity_cli',
      name: 'Antigravity CLI (Native agy.exe)',
      icon: Terminal,
      color: '#FF0000',
      description: 'Native CLI engine running on this workstation. High-performance, zero API billing, and local session isolation.',
      apiEndpoint: 'CLI Subprocess (`agy.exe models`)',
      path: 'C:\\Users\\Rubin\\.gemini\\bin\\agy.exe',
      supportsKeyConfig: false
    },
    {
      id: 'gemini',
      name: 'Google Gemini API',
      icon: Sparkles,
      color: '#3EA6FF',
      description: 'Official Google Gemini 2.0 Flash & 1.5 Pro multimodal API for cloud script directing and high-throughput vision.',
      apiEndpoint: 'GET https://generativelanguage.googleapis.com/v1beta/models',
      supportsKeyConfig: true,
      keyValue: geminiKey,
      setKeyValue: setGeminiKey,
      placeholder: 'AIzaSy...'
    },
    {
      id: 'grok',
      name: 'xAI Grok API',
      icon: Zap,
      color: '#F59E0B',
      description: 'xAI Grok-2 real-time reasoning model engineered for sharp hooks, counter-intuitive perspectives, and witty narration.',
      apiEndpoint: 'GET https://api.x.ai/v1/models',
      supportsKeyConfig: true,
      keyValue: grokKey,
      setKeyValue: setGrokKey,
      placeholder: 'xai-...'
    }
  ];

  return (
    <div className="space-y-6">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2">
            <h1 className="text-2xl font-bold tracking-tight text-white">AI Provider Gateway</h1>
            <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30 uppercase">
              LIVE SERVICE API MODELS
            </span>
          </div>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Dynamic model discovery via Google Generative AI REST API, xAI Models endpoint, and native Antigravity CLI. Select active models in real time.
          </p>
        </div>

        <button
          onClick={fetchStatus}
          className="yt-btn-secondary text-xs flex items-center space-x-1.5"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh All Service APIs</span>
        </button>
      </div>

      {savedNotice && (
        <div className="bg-[#2BA640]/20 border border-[#2BA640]/40 p-3 rounded-xl flex items-center space-x-2 text-xs text-[#2BA640] animate-fadeIn">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>{savedNotice}</span>
        </div>
      )}

      {/* Provider Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {providersList.map((p) => {
          const health = healthMap[p.id] || { status: 'UNKNOWN', latency_ms: 0, message: '' };
          const isActive = activeProvider === p.id;
          const liveModels = modelsMap[p.id] || [];
          const activeModel = activeModelsMap[p.id] || (liveModels.length > 0 ? liveModels[0].id : '');
          const isFetchingThis = fetchingModelsKey === p.id;

          return (
            <div
              key={p.id}
              className={`yt-card p-5 space-y-5 flex flex-col justify-between transition-all ${
                isActive ? 'border-[#FF0000] ring-1 ring-[#FF0000]/30 shadow-lg' : 'hover:border-[#4F4F4F]'
              }`}
            >
              <div className="space-y-4">
                {/* Header & Active Badge */}
                <div className="flex items-start justify-between">
                  <div className="flex items-center space-x-3">
                    <div
                      style={{ backgroundColor: `${p.color}20`, color: p.color, borderColor: `${p.color}40` }}
                      className="w-10 h-10 rounded-xl flex items-center justify-center border shrink-0"
                    >
                      <p.icon className="w-5 h-5" />
                    </div>
                    <div>
                      <h3 className="font-bold text-sm text-white">{p.name}</h3>
                      <span className="text-[10px] text-[#AAAAAA] font-mono">{p.id}</span>
                    </div>
                  </div>

                  {isActive && (
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-[#FF0000] text-white uppercase tracking-wider">
                      ACTIVE
                    </span>
                  )}
                </div>

                {/* Description */}
                <p className="text-xs text-[#AAAAAA] leading-relaxed">{p.description}</p>

                {/* Health & Latency Status */}
                <div className="bg-[#151515] p-3 rounded-xl border border-[#2B2B2B] space-y-1.5 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="text-[10px] uppercase font-bold text-[#AAAAAA]">Status</span>
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded flex items-center space-x-1 ${
                      health.status === 'HEALTHY'
                        ? 'bg-[#2BA640]/20 text-[#2BA640] border border-[#2BA640]/30'
                        : 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30'
                    }`}>
                      <span className="w-1.5 h-1.5 rounded-full bg-current" />
                      <span>{health.status}</span>
                    </span>
                  </div>
                  <div className="flex items-center justify-between text-[#717171] font-mono text-[11px]">
                    <span>Latency</span>
                    <span className="text-white">{health.latency_ms ? `${health.latency_ms}ms` : '--'}</span>
                  </div>
                  {health.message && (
                    <p className="text-[11px] text-[#A0A0A0] pt-1 truncate">{health.message}</p>
                  )}
                </div>

                {/* API Discovery Source */}
                <div className="bg-[#121212] p-2.5 rounded-xl border border-[#292929] space-y-1 text-xs">
                  <span className="text-[10px] uppercase font-bold text-[#3EA6FF]">Discovery Endpoint</span>
                  <p className="text-[11px] text-[#888888] font-mono truncate">{p.apiEndpoint}</p>
                </div>

                {/* Live Models List with Dynamic Selector */}
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-1.5">
                      <Layers className="w-3.5 h-3.5 text-[#FF0000]" />
                      <span className="text-[10px] uppercase font-bold text-white tracking-wider">
                        Live Models ({liveModels.length})
                      </span>
                    </div>

                    <button
                      onClick={() => handleFetchModelsForProvider(p.id)}
                      disabled={isFetchingThis}
                      className="text-[10px] text-[#3EA6FF] hover:underline flex items-center space-x-1 disabled:opacity-50"
                      title="Call Service API to refresh models"
                    >
                      <RefreshCw className={`w-3 h-3 ${isFetchingThis ? 'animate-spin' : ''}`} />
                      <span>Sync Live</span>
                    </button>
                  </div>

                  {/* Active Selected Model Notice */}
                  {activeModel && (
                    <div className="bg-[#242424] px-2.5 py-1.5 rounded-lg border border-[#3E3E3E] flex items-center justify-between text-xs">
                      <span className="text-[10px] text-[#AAAAAA]">Active Model:</span>
                      <span className="text-xs font-mono font-bold text-[#2BA640] truncate max-w-[170px]">
                        {activeModel}
                      </span>
                    </div>
                  )}

                  {/* Models List Scroll Box */}
                  <div className="max-h-48 overflow-y-auto space-y-1.5 pr-1 border border-[#2D2D2D] rounded-xl p-2 bg-[#141414]">
                    {liveModels.length > 0 ? (
                      liveModels.map((m) => {
                        const isCurrentActive = activeModel === m.id;
                        return (
                          <div
                            key={m.id}
                            onClick={() => handleSelectModel(p.id, m.id)}
                            className={`p-2 rounded-lg border cursor-pointer transition-all flex items-start justify-between gap-2 text-xs ${
                              isCurrentActive
                                ? 'bg-[#2A2A2A] border-[#FF0000] text-white'
                                : 'bg-[#1E1E1E] border-[#2C2C2C] text-[#AAAAAA] hover:border-[#444444] hover:text-white'
                            }`}
                          >
                            <div className="space-y-0.5 overflow-hidden">
                              <div className="flex items-center space-x-1.5">
                                <span className="font-semibold text-xs text-white truncate">
                                  {m.display_name || m.id}
                                </span>
                                {isCurrentActive && (
                                  <span className="text-[9px] font-bold px-1 rounded bg-[#FF0000] text-white">
                                    IN USE
                                  </span>
                                )}
                              </div>
                              <span className="text-[10px] font-mono text-[#717171] block truncate">
                                {m.id}
                              </span>
                              {m.description && (
                                <p className="text-[10px] text-[#888888] line-clamp-1">
                                  {m.description}
                                </p>
                              )}
                            </div>

                            <button
                              type="button"
                              onClick={(e) => {
                                e.stopPropagation();
                                handleSelectModel(p.id, m.id);
                              }}
                              className={`p-1 rounded shrink-0 ${
                                isCurrentActive ? 'text-[#FF4E45]' : 'text-[#555555] hover:text-white'
                              }`}
                            >
                              <Check className="w-4 h-4" />
                            </button>
                          </div>
                        );
                      })
                    ) : (
                      <div className="text-center py-4 text-[11px] text-[#717171] space-y-1">
                        <p>No live models loaded yet.</p>
                        <button
                          onClick={() => handleFetchModelsForProvider(p.id)}
                          className="text-[#3EA6FF] hover:underline text-[10px]"
                        >
                          Fetch from service API
                        </button>
                      </div>
                    )}
                  </div>
                </div>

                {/* Path or API Key Input */}
                {p.path && (
                  <div className="space-y-1">
                    <span className="text-[10px] uppercase font-bold text-[#AAAAAA]">Executable Path</span>
                    <div className="bg-[#121212] p-2 rounded-lg border border-[#2C2C2C] text-[10px] font-mono text-[#3EA6FF] truncate">
                      {p.path}
                    </div>
                  </div>
                )}

                {p.supportsKeyConfig && (
                  <div className="space-y-1.5 pt-1">
                    <span className="text-[10px] uppercase font-bold text-[#AAAAAA]">API Key Config</span>
                    <div className="flex space-x-1.5">
                      <input
                        type="password"
                        value={p.keyValue}
                        onChange={(e) => p.setKeyValue && p.setKeyValue(e.target.value)}
                        placeholder={p.placeholder}
                        className="w-full bg-[#121212] border border-[#383838] rounded-lg px-2.5 py-1 text-xs text-white placeholder-[#555555] focus:outline-none focus:border-[#FF0000]"
                      />
                      <button
                        onClick={() => p.keyValue && handleSaveKey(p.id, p.keyValue)}
                        className="yt-btn-secondary text-xs px-2.5 py-1 shrink-0"
                      >
                        Save & Query Models
                      </button>
                    </div>
                  </div>
                )}
              </div>

              {/* Action Buttons */}
              <div className="pt-4 border-t border-[#2F2F2F] flex items-center space-x-2">
                <button
                  onClick={() => handleTest(p.id)}
                  disabled={testingKey === p.id}
                  className="yt-btn-secondary text-xs flex-1 flex items-center justify-center space-x-1.5 py-2"
                >
                  {testingKey === p.id ? (
                    <>
                      <div className="w-3 h-3 border-2 border-white border-t-transparent rounded-full animate-spin" />
                      <span>Pinging API...</span>
                    </>
                  ) : (
                    <>
                      <Activity className="w-3.5 h-3.5" />
                      <span>Ping Service API</span>
                    </>
                  )}
                </button>

                {!isActive ? (
                  <button
                    onClick={() => handleSetActive(p.id)}
                    className="yt-btn-primary text-xs flex-1 py-2"
                  >
                    Set as Active Provider
                  </button>
                ) : (
                  <button disabled className="yt-btn-secondary opacity-50 text-xs flex-1 py-2 cursor-default">
                    Active Default
                  </button>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
