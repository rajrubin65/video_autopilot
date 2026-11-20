import React, { useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import { Header } from './Header';
import { Sidebar } from './Sidebar';
import { useStudioStore } from '../../store/useStudioStore';
import { api } from '../../services/api';

export const MainLayout: React.FC = () => {
  const { sidebarExpanded, setCurrentChannel, setChannels } = useStudioStore();

  useEffect(() => {
    // Fetch channels on mount
    api.getChannels().then((data) => {
      if (data && data.length > 0) {
        setChannels(data);
        setCurrentChannel(data[0]);
      }
    }).catch(console.error);
  }, [setCurrentChannel, setChannels]);

  return (
    <div className="min-h-screen bg-[#0F0F0F] text-[#F1F1F1] flex flex-col">
      <Header />
      <div className="flex flex-1 pt-14">
        <Sidebar />
        <main
          className={`flex-1 transition-all duration-200 overflow-y-auto p-6 ${
            sidebarExpanded ? 'ml-64' : 'ml-[72px]'
          }`}
        >
          <div className="max-w-7xl mx-auto">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
};
