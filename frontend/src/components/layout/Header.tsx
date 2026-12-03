import React, { useEffect, useState } from 'react';
import { Menu, Search, Plus, Bell, Sparkles, ChevronDown } from 'lucide-react';
import { useStudioStore } from '../../store/useStudioStore';
import { useNavigate } from 'react-router-dom';
import { api } from '../../services/api';
import { NotificationItem } from '../../types';

export const Header: React.FC = () => {
  const { toggleSidebar, searchQuery, setSearchQuery, currentChannel, unreadNotifications, setUnreadNotifications } = useStudioStore();
  const navigate = useNavigate();
  const [showNotifications, setShowNotifications] = useState(false);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);

  const loadNotifications = async () => {
    try {
      const list = await api.getNotifications();
      setNotifications(list);
      setUnreadNotifications(list.filter((n) => !n.is_read).length);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    if (showNotifications) {
      loadNotifications();
    }
  }, [showNotifications]);

  return (
    <header className="h-14 bg-[#0F0F0F] border-b border-[#282828] flex items-center justify-between px-4 fixed top-0 left-0 right-0 z-50 select-none">
      {/* Left: Hamburger & YouTube Studio Brand */}
      <div className="flex items-center space-x-4">
        <button
          onClick={toggleSidebar}
          className="p-2 rounded-full hover:bg-[#272727] text-[#AAAAAA] hover:text-white transition-colors"
          title="Toggle Navigation"
        >
          <Menu className="w-5 h-5" />
        </button>

        <div
          onClick={() => navigate('/')}
          className="flex items-center space-x-2 cursor-pointer group"
        >
          {/* YouTube Studio Logo */}
          <div className="w-8 h-8 rounded-lg bg-[#FF0000] flex items-center justify-center shadow-lg group-hover:scale-105 transition-transform">
            <svg className="w-5 h-5 fill-white ml-0.5" viewBox="0 0 24 24">
              <path d="M8 5v14l11-7z" />
            </svg>
          </div>
          <div className="flex items-center space-x-1.5">
            <span className="font-bold text-lg tracking-tight text-white">Studio</span>
            <span className="text-[10px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30">
              AI PRO
            </span>
          </div>
        </div>

        {/* Current Channel Pill */}
        <div className="hidden lg:flex items-center space-x-2 bg-[#1F1F1F] px-2.5 py-1 rounded-full border border-[#333333] hover:border-[#444444] cursor-pointer">
          <div className="w-5 h-5 rounded-full bg-gradient-to-tr from-[#FF0000] to-purple-600 flex items-center justify-center text-[10px] font-bold text-white">
            A
          </div>
          <span className="text-xs font-medium text-[#E0E0E0]">
            {currentChannel?.name || 'Apex AI Creator Lab'}
          </span>
          <ChevronDown className="w-3 h-3 text-[#AAAAAA]" />
        </div>
      </div>

      {/* Center: YouTube Search Bar */}
      <div className="flex-1 max-w-xl mx-4">
        <div className="relative flex items-center w-full">
          <div className="flex items-center w-full bg-[#121212] border border-[#303030] focus-within:border-[#3EA6FF] rounded-full overflow-hidden transition-all shadow-inner">
            <div className="pl-4 pr-2 text-[#717171]">
              <Search className="w-4 h-4" />
            </div>
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search trending topics, scripts, scene prompts or audio..."
              className="w-full bg-transparent py-1.5 text-sm text-[#F1F1F1] placeholder-[#717171] focus:outline-none"
            />
          </div>
        </div>
      </div>

      {/* Right: Create Button & Actions */}
      <div className="flex items-center space-x-3">
        {/* Create Button with YouTube Red */}
        <button
          onClick={() => navigate('/scripts')}
          className="flex items-center space-x-2 bg-[#272727] hover:bg-[#383838] border border-[#3F3F3F] text-white px-3.5 py-1.5 rounded-full text-xs font-medium transition-all group"
        >
          <div className="w-4 h-4 rounded-full bg-[#FF0000] flex items-center justify-center text-white">
            <Plus className="w-3 h-3 stroke-[3]" />
          </div>
          <span>CREATE</span>
        </button>

        {/* Prompt Refiner Quick Action */}
        <button
          onClick={() => navigate('/video-lab')}
          className="hidden sm:flex items-center space-x-1.5 bg-[#FF0000] hover:bg-[#CC0000] text-white px-3 py-1.5 rounded-full text-xs font-medium shadow-md transition-all"
        >
          <Sparkles className="w-3.5 h-3.5" />
          <span>Video Lab</span>
        </button>

        {/* Notification Bell */}
        <div className="relative">
          <button
            onClick={() => setShowNotifications(!showNotifications)}
            className="p-2 rounded-full hover:bg-[#272727] text-[#AAAAAA] hover:text-white relative transition-colors"
          >
            <Bell className="w-5 h-5" />
            {unreadNotifications > 0 && (
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-[#FF0000] animate-pulse" />
            )}
          </button>

          {showNotifications && (
            <div className="absolute right-0 mt-2 w-80 bg-[#1F1F1F] border border-[#3F3F3F] rounded-xl shadow-yt-dropdown py-2 z-50">
              <div className="px-4 py-2 border-b border-[#333333] flex items-center justify-between">
                <span className="font-semibold text-xs text-white">Studio Notifications</span>
                <button
                  onClick={async () => {
                    await api.markAllNotificationsRead().catch(() => {});
                    loadNotifications();
                  }}
                  className="text-[10px] text-[#3EA6FF] cursor-pointer hover:underline"
                >
                  Mark all read
                </button>
              </div>
              <div className="divide-y divide-[#2B2B2B] text-xs max-h-80 overflow-y-auto">
                {notifications.length === 0 ? (
                  <div className="px-4 py-6 text-center text-[#AAAAAA]">No notifications yet.</div>
                ) : (
                  notifications.map((n) => (
                    <div
                      key={n.id}
                      onClick={async () => {
                        await api.markNotificationRead(n.id).catch(() => {});
                        setShowNotifications(false);
                        const target =
                          n.metadata_json?.target_path ||
                          (n.metadata_json?.pipeline_id ? '/pipelines' : '/videos');
                        navigate(target);
                      }}
                      className={`px-4 py-3 hover:bg-[#282828] cursor-pointer ${!n.is_read ? 'bg-[#252525]' : ''}`}
                    >
                      <div className="flex items-center space-x-1.5 font-medium text-[11px] text-[#3EA6FF]">
                        <span className={`w-1.5 h-1.5 rounded-full ${!n.is_read ? 'bg-[#FF4E45]' : 'bg-[#2BA640]'}`} />
                        <span>{n.title}</span>
                      </div>
                      <p className="text-[#E0E0E0] mt-0.5">{n.message}</p>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}
        </div>

        {/* User Channel Avatar */}
        <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-[#FF0000] to-purple-600 flex items-center justify-center font-bold text-xs text-white ring-2 ring-[#3F3F3F] cursor-pointer hover:ring-[#FF0000] transition-all">
          A
        </div>
      </div>
    </header>
  );
};
