import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer';
import Landing from '../pages/Landing';
import Dashboard from '../pages/Dashboard';
import CodeReview from '../pages/CodeReview';
import Documentation from '../pages/Documentation';
import History from '../pages/History';

export const AppRoutes: React.FC = () => {
  return (
    <Router>
      <div className="flex flex-col min-h-screen">
        <Navbar />
        <main className="flex-1">
          <Routes>
            {/* Landing Page */}
            <Route path="/" element={<Landing />} />

            {/* Dashboard Routes */}
            <Route path="/dashboard" element={<Dashboard />}>
              <Route path="review" element={<CodeReview />} />
              <Route path="documentation" element={<Documentation />} />
              <Route path="history" element={<History />} />
              <Route index element={<Navigate to="review" replace />} />
            </Route>

            {/* Catch-all */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
        <Footer />
      </div>
    </Router>
  );
};

export default AppRoutes;
