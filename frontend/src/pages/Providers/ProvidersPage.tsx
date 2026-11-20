import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { ProviderHealth } from '../../types';
import {
  Cpu, Terminal, Sparkles, Zap, CheckCircle2,
  RefreshCw, Key, ShieldCheck, ArrowRight, Activity
} from 'lucide-react';

export const ProvidersPage: React.FC = () => {
  const [healthMap, setHealthMap] = useState<Record<string, ProviderHealth>>({});
  const [activeProvider, setActiveProvider] = useState<string>('antigravity_cli');
  const [testingKey, setTestingKey] = useState<string | null>(null);
  const [geminiKey, setGeminiKey] = useState('');
  const [grokKey, setGrokKey] = useState('');
  const [savedNotice, setSavedNotice] = useState<string | null>(null);

  const fetchStatus = async () => {
    try {
      const [health, active] = await Promise.all([
        api.getProvidersHealth(),
        api.getActiveProvider()
      ]);
      setHealthMap(health);
      if (active?.active_llm_provider) {
        setActiveProvider(active.active_llm_provider);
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
    } catch (e) {
      console.error(e);
    } finally {
      setTestingKey(null);
    }
  };

  const handleSetActive = async (key: string) => {
    try {
      await api.setActiveProvider(key);
      setActiveProvider(key);
      setSavedNotice(`Switched active LLM provider to ${key.toUpperCase()}`);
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
      models: [
        'gemini-3.8-flash-high',
        'gemini-3.8-flash-medium',
        'claude-sonnet-4-6',
        'claude-opus-4-6-thinking',
        'gpt-oss-120b-medium'
      ],
      path: 'C:\\Users\\Rubin\\.gemini\\bin\\agy.exe',
      supportsKeyConfig: false
    },
    {
      id: 'gemini',
      name: 'Google Gemini API',
      icon: Sparkles,
      color: '#3EA6FF',
      description: 'Official Google Gemini 2.0 Flash & 1.5 Pro multimodal API for cloud script directing and high-throughput vision.',
      models: ['gemini-2.0-flash', 'gemini-1.5-pro', 'gemini-1.5-flash'],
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
      models: ['grok-2-latest', 'grok-2-mini', 'grok-beta'],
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
              MULTI-MODEL ROUTING
            </span>
          </div>
          <p className="text-xs text-[#AAAAAA] mt-1">
            Configure native Antigravity CLI, Google Gemini, and xAI Grok adapters with capability-based routing and seamless fallback.
          </p>
        </div>

        <button
          onClick={fetchStatus}
          className="yt-btn-secondary text-xs flex items-center space-x-1.5"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Refresh All Statuses</span>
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

                {/* Supported Models Pills */}
                <div className="space-y-1.5">
                  <span className="text-[10px] uppercase font-bold text-[#AAAAAA] tracking-wider">Models</span>
                  <div className="flex flex-wrap gap-1">
                    {p.models.map((m, idx) => (
                      <span key={idx} className="text-[10px] font-mono bg-[#272727] text-[#D0D0D0] px-2 py-0.5 rounded">
                        {m}
                      </span>
                    ))}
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
                        Save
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
                      <span>Testing...</span>
                    </>
                  ) : (
                    <>
                      <Activity className="w-3.5 h-3.5" />
                      <span>Test Live Ping</span>
                    </>
                  )}
                </button>

                {!isActive ? (
                  <button
                    onClick={() => handleSetActive(p.id)}
                    className="yt-btn-primary text-xs flex-1 py-2"
                  >
                    Set as Default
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
