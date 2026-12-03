import React, { useEffect, useState } from 'react';
import { Outlet, useNavigate } from 'react-router-dom';
import { BellRing, CheckCircle2, X } from 'lucide-react';
import { Header } from './Header';
import { Sidebar } from './Sidebar';
import { useStudioStore } from '../../store/useStudioStore';
import { api } from '../../services/api';
import { NotificationItem } from '../../types';

export const MainLayout: React.FC = () => {
  const { sidebarExpanded, setCurrentChannel, setChannels, setUnreadNotifications } = useStudioStore();
  const navigate = useNavigate();
  const [activeAlert, setActiveAlert] = useState<NotificationItem | null>(null);

  useEffect(() => {
    // Fetch channels on mount
    api.getChannels().then((data) => {
      if (data && data.length > 0) {
        setChannels(data);
        setCurrentChannel(data[0]);
      }
    }).catch(console.error);
  }, [setCurrentChannel, setChannels]);

  useEffect(() => {
    const checkNotifications = async () => {
      try {
        const list = await api.getNotifications();
        const unread = list.filter((n) => !n.is_read);
        setUnreadNotifications(unread.length);

        const seenRaw = localStorage.getItem('seen_desktop_notifs');
        const seenIds: string[] = seenRaw ? JSON.parse(seenRaw) : [];

        for (const n of unread) {
          if (!seenIds.includes(n.id)) {
            seenIds.push(n.id);
            setActiveAlert(n);

            const desktopEnabled = localStorage.getItem('desktop_notifications_enabled') !== 'false';
            if (desktopEnabled && 'Notification' in window && Notification.permission === 'granted') {
              const notif = new Notification(n.title, {
                body: `${n.message} (Click to review & confirm)`,
                requireInteraction: true,
                tag: n.id,
              });
              notif.onclick = () => {
                window.focus();
                const target =
                  n.metadata_json?.target_path ||
                  (n.metadata_json?.pipeline_id ? '/pipelines' : '/videos');
                navigate(target);
                api.markNotificationRead(n.id).catch(() => {});
                notif.close();
              };
            }
          }
        }
        localStorage.setItem('seen_desktop_notifs', JSON.stringify(seenIds.slice(-100)));
      } catch {
        // Ignore transient polling errors
      }
    };

    checkNotifications();
    const timer = setInterval(checkNotifications, 8000);
    return () => clearInterval(timer);
  }, [navigate, setUnreadNotifications]);

  const handleConfirmAlert = async () => {
    if (!activeAlert) return;
    const target =
      activeAlert.metadata_json?.target_path ||
      (activeAlert.metadata_json?.pipeline_id ? '/pipelines' : '/videos');
    await api.markNotificationRead(activeAlert.id).catch(() => {});
    setActiveAlert(null);
    navigate(target);
  };

  return (
    <div className="h-screen w-screen overflow-hidden bg-[#0F0F0F] text-[#F1F1F1] flex flex-col">
      {/* Fixed YouTube Studio Header */}
      <Header />

      {/* Main Workspace Area (Fixed height below header: calc(100vh - 3.5rem)) */}
      <div className="flex flex-1 mt-14 h-[calc(100vh-3.5rem)] overflow-hidden relative">
        {/* Left Sidebar */}
        <Sidebar />

        {/* Right Main Content Panel with smooth vertical scrolling */}
        <main
          id="main-scroll-container"
          className={`flex-1 h-full overflow-y-auto overflow-x-hidden p-6 transition-all duration-200 ${
            sidebarExpanded ? 'ml-64' : 'ml-[72px]'
          }`}
        >
          <div className="max-w-7xl mx-auto pb-20">
            <Outlet />
          </div>
        </main>
      </div>

      {/* Persistent In-App Confirmation Toast */}
      {activeAlert && (
        <div className="fixed bottom-5 right-5 z-50 max-w-sm w-full bg-[#1F1F1F] border border-amber-500/60 rounded-2xl p-4 shadow-2xl space-y-3">
          <div className="flex items-start justify-between gap-2">
            <div className="flex items-center gap-2 text-amber-400 text-xs font-bold">
              <BellRing className="w-4 h-4 shrink-0" />
              <span>{activeAlert.title}</span>
            </div>
            <button
              onClick={async () => {
                await api.markNotificationRead(activeAlert.id).catch(() => {});
                setActiveAlert(null);
              }}
              className="text-[#AAAAAA] hover:text-white"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
          <p className="text-xs text-[#E0E0E0]">{activeAlert.message}</p>
          <div className="flex justify-end gap-2">
            <button
              onClick={async () => {
                await api.markNotificationRead(activeAlert.id).catch(() => {});
                setActiveAlert(null);
              }}
              className="yt-btn-secondary text-[11px]"
            >
              Dismiss
            </button>
            <button onClick={handleConfirmAlert} className="yt-btn-primary text-[11px] flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5" />
              <span>Review &amp; Confirm</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
