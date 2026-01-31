import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { FileText, BarChart3, History, Code2, Sparkles } from 'lucide-react';

interface SidebarProps {
  isOpen?: boolean;
  onClose?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isOpen = true, onClose }) => {
  const location = useLocation();

  const isActive = (path: string) => location.pathname === path;

  const navItems = [
    {
      icon: FileText,
      label: 'Code Review',
      path: '/dashboard/review',
    },
    {
      icon: BarChart3,
      label: 'Documentation',
      path: '/dashboard/documentation',
    },
    {
      icon: History,
      label: 'History',
      path: '/dashboard/history',
    },
  ];

  return (
    <>
      {/* Overlay for mobile */}
      {isOpen && (
        <div
          className="lg:hidden fixed inset-0 bg-black/50 z-40 backdrop-blur-sm"
          onClick={onClose}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed left-0 top-16 bottom-0 z-50 w-64 bg-gradient-to-b from-blue-600 via-teal-500 to-cyan-400 overflow-y-auto transition-all transform shadow-2xl ${
          isOpen ? 'translate-x-0' : '-translate-x-full'
        } lg:static lg:translate-x-0 lg:top-0`}
      >
        {/* Logo Section (visible on desktop only) */}
        <div className="hidden lg:flex items-center gap-2 p-6 border-b border-white/20">
          <div className="relative">
            <Code2 className="w-8 h-8 text-white" />
            <Sparkles className="w-4 h-4 text-yellow-300 absolute -top-1 -right-1 animate-pulse" />
          </div>
          <span className="text-xl font-bold text-white tracking-tight">
            Code<span className="text-yellow-300">Pilot</span>
          </span>
        </div>

        <nav className="p-4 space-y-2">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = isActive(item.path);

            return (
              <Link
                key={item.path}
                to={item.path}
                onClick={onClose}
                className={`flex items-center gap-3 px-4 py-4 rounded-xl font-semibold transition-all duration-200 ${
                  active
                    ? 'bg-white text-indigo-700 shadow-lg scale-105'
                    : 'text-white/80 hover:text-white hover:bg-white/10 hover:scale-102'
                }`}
              >
                <Icon className={`w-5 h-5 ${active ? 'text-indigo-600' : ''}`} />
                {item.label}
              </Link>
            );
          })}
        </nav>

        {/* Footer */}
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-white/20 bg-black/10">
          <p className="text-xs text-white/70">
            Version <strong className="text-white">0.1.0</strong>
          </p>
        </div>
      </aside>
    </>
  );
};

export default Sidebar;
