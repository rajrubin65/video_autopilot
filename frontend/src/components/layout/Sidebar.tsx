import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, Flame, Lightbulb, FileText, Video,
  Film, Users, CalendarClock, Send, BarChart3,
  Cpu, BookOpen, Settings, ExternalLink, ShieldCheck, Workflow
} from 'lucide-react';
import { useStudioStore } from '../../store/useStudioStore';

export const Sidebar: React.FC = () => {
  const { sidebarExpanded, currentChannel } = useStudioStore();

  const workspaceNav = [
    { label: 'Dashboard', path: '/', icon: LayoutDashboard },
    { label: 'Trend Intelligence', path: '/trends', icon: Flame, badge: 'LIVE' },
    { label: 'Content Ideas', path: '/ideas', icon: Lightbulb },
    { label: 'Script Generation Lab', path: '/scripts', icon: FileText },
    { label: 'Video Generation Lab', path: '/video-lab', icon: Video, badge: 'AI' },
    { label: 'Video Pipeline', path: '/pipelines', icon: Workflow, badge: 'AUTO' },
    { label: 'Generated Videos', path: '/videos', icon: Film },
    { label: 'Video Editor', path: '/editor', icon: Film },
    { label: 'Character & Assets', path: '/assets', icon: Users },
  ];

  const managementNav = [
    { label: 'Scheduler & Rules', path: '/scheduler', icon: CalendarClock },
    { label: 'Publishing Manager', path: '/publishing', icon: Send },
    { label: 'Analytics', path: '/analytics', icon: BarChart3 },
    { label: 'AI Provider Gateway', path: '/providers', icon: Cpu },
    { label: 'Prompt Library', path: '/prompts', icon: BookOpen },
    { label: 'Settings', path: '/settings', icon: Settings },
  ];

  return (
    <aside
      className={`fixed top-14 left-0 bottom-0 bg-[#0F0F0F] border-r border-[#282828] transition-all duration-200 z-40 flex flex-col justify-between overflow-y-auto overflow-x-hidden ${
        sidebarExpanded ? 'w-64' : 'w-[72px]'
      }`}
    >
      <div>
        {/* Channel Info Card (when expanded) */}
        {sidebarExpanded && (
          <div className="p-4 mx-3 my-3 bg-[#1F1F1F] rounded-xl border border-[#333333] flex items-center space-x-3">
            <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-[#FF0000] to-purple-600 flex items-center justify-center font-bold text-sm text-white shrink-0 shadow">
              A
            </div>
            <div className="overflow-hidden">
              <h4 className="font-semibold text-xs text-white truncate">
                {currentChannel?.name || 'Apex AI Creator Lab'}
              </h4>
              <p className="text-[10px] text-[#AAAAAA] truncate">Your AI Studio Channel</p>
            </div>
          </div>
        )}

        {/* Section: WORKSPACE */}
        <div className="px-3 py-2">
          {sidebarExpanded && (
            <div className="px-3 pb-2 text-[10px] font-bold uppercase tracking-wider text-[#717171]">
              Workspace
            </div>
          )}
          <nav className="space-y-0.5">
            {workspaceNav.map((item) => (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) =>
                  `flex items-center px-3 py-2.5 rounded-xl text-xs font-medium transition-colors group relative ${
                    isActive
                      ? 'bg-[#272727] text-white font-semibold'
                      : 'text-[#AAAAAA] hover:bg-[#1F1F1F] hover:text-[#F1F1F1]'
                  } ${!sidebarExpanded && 'justify-center'}`
                }
              >
                {({ isActive }) => (
                  <>
                    {/* Active left indicator like YouTube Studio */}
                    {isActive && (
                      <span className="absolute left-0 top-2 bottom-2 w-1 bg-[#FF0000] rounded-r-md" />
                    )}
                    <item.icon
                      className={`w-4 h-4 shrink-0 transition-colors ${
                        isActive ? 'text-[#FF0000]' : 'text-[#AAAAAA] group-hover:text-white'
                      }`}
                    />
                    {sidebarExpanded && (
                      <span className="ml-3 truncate flex-1">{item.label}</span>
                    )}
                    {sidebarExpanded && item.badge && (
                      <span className="text-[9px] font-bold px-1.5 py-0.2 rounded bg-[#FF0000]/20 text-[#FF4E45] border border-[#FF0000]/30 ml-auto">
                        {item.badge}
                      </span>
                    )}
                  </>
                )}
              </NavLink>
            ))}
          </nav>
        </div>

        <div className="my-2 border-t border-[#282828] mx-3" />

        {/* Section: MANAGEMENT */}
        <div className="px-3 py-2">
          {sidebarExpanded && (
            <div className="px-3 pb-2 text-[10px] font-bold uppercase tracking-wider text-[#717171]">
              Management
            </div>
          )}
          <nav className="space-y-0.5">
            {managementNav.map((item) => (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) =>
                  `flex items-center px-3 py-2.5 rounded-xl text-xs font-medium transition-colors group relative ${
                    isActive
                      ? 'bg-[#272727] text-white font-semibold'
                      : 'text-[#AAAAAA] hover:bg-[#1F1F1F] hover:text-[#F1F1F1]'
                  } ${!sidebarExpanded && 'justify-center'}`
                }
              >
                {({ isActive }) => (
                  <>
                    {isActive && (
                      <span className="absolute left-0 top-2 bottom-2 w-1 bg-[#FF0000] rounded-r-md" />
                    )}
                    <item.icon
                      className={`w-4 h-4 shrink-0 transition-colors ${
                        isActive ? 'text-[#FF0000]' : 'text-[#AAAAAA] group-hover:text-white'
                      }`}
                    />
                    {sidebarExpanded && (
                      <span className="ml-3 truncate">{item.label}</span>
                    )}
                  </>
                )}
              </NavLink>
            ))}
          </nav>
        </div>
      </div>

      {/* Sidebar Footer */}
      {sidebarExpanded && (
        <div className="p-4 border-t border-[#282828] text-[11px] text-[#717171] space-y-1">
          <div className="flex items-center space-x-1.5 text-[#2BA640]">
            <ShieldCheck className="w-3.5 h-3.5" />
            <span className="font-medium text-[10px]">WAL Storage Active</span>
          </div>
          <p className="text-[10px]">YouTube Studio UI • v1.0.0</p>
        </div>
      )}
    </aside>
  );
};
