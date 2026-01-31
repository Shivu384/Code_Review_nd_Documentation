import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { Code2, Sparkles } from 'lucide-react';

export const Navbar: React.FC = () => {
  const location = useLocation();

  return (
    <nav className="sticky top-0 z-50 bg-gradient-to-r from-blue-600 via-teal-500 to-cyan-400 backdrop-blur-lg shadow-lg">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-2 hover:scale-105 transition-transform group">
            <div className="relative">
              <Code2 className="w-7 h-7 text-white" />
              <Sparkles className="w-3 h-3 text-yellow-300 absolute -top-1 -right-1 animate-pulse" />
            </div>
            <span className="text-xl font-bold text-white tracking-tight">
              Code<span className="text-yellow-300">Pilot</span>
            </span>
          </Link>

          {/* Navigation */}
          <div className="flex items-center gap-6">
            <Link
              to="/"
              className={`text-sm font-semibold transition-all px-4 py-2 rounded-lg ${
                location.pathname === '/'
                  ? 'bg-white/20 text-white shadow-md'
                  : 'text-white/80 hover:text-white hover:bg-white/10'
              }`}
            >
              Home
            </Link>
            <Link
              to="/dashboard"
              className={`text-sm font-semibold transition-all px-4 py-2 rounded-lg ${
                location.pathname.startsWith('/dashboard')
                  ? 'bg-white/20 text-white shadow-md'
                  : 'text-white/80 hover:text-white hover:bg-white/10'
              }`}
            >
              Dashboard
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
