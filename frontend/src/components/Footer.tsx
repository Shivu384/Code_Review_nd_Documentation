import React from 'react';
import { Code2, Sparkles } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="bg-gradient-to-r from-blue-600 via-teal-500 to-cyan-400 text-white py-8 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <div className="relative">
              <Code2 className="w-6 h-6 text-white" />
              <Sparkles className="w-3 h-3 text-yellow-300 absolute -top-1 -right-1" />
            </div>
            <span className="font-bold text-lg">CodePilot</span>
          </div>
          
          <p className="text-sm text-white/80">
            © {new Date().getFullYear()} CodePilot. AI-Powered Code Review & Documentation Bot.
          </p>
          
          <div className="flex items-center gap-6">
            <a
              href="#"
              className="text-sm text-white/80 hover:text-white transition-colors"
            >
              Privacy
            </a>
            <a
              href="#"
              className="text-sm text-white/80 hover:text-white transition-colors"
            >
              Terms
            </a>
            <a
              href="#"
              className="text-sm text-white/80 hover:text-white transition-colors"
            >
              Support
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
