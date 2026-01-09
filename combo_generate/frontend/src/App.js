import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import Login from './Login';
import GridSelector from './comboPage/GridSelector';
import ComboUpdatePage from './comboUpdate/ComboUpdatePage';
import SideMenu from './components/SideMenu';
import Home from './pages/Home';
import SearchPage from './searchPage/searchPage';
import PatternSearch from './pages/PatternSearch';
import N3SearchPage from './n3_searchPage/n3_searchPage';

import './App.css';

// Wrapper component to handle authentication and layout
const AppContent = () => {
  const [token, setToken] = useState(localStorage.getItem('jwt') || '');
  const [isMenuOpen, setIsMenuOpen] = useState(window.innerWidth > 768);
  const location = useLocation();

  // Close menu when route changes on mobile
  useEffect(() => {
    if (window.innerWidth <= 768) {
      setIsMenuOpen(false);
    }
  }, [location]);

  // Handle window resize
  useEffect(() => {
    const handleResize = () => {
      if (window.innerWidth > 768) {
        setIsMenuOpen(true);
      } else {
        setIsMenuOpen(false);
      }
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const handleLogin = (newToken) => {
    localStorage.setItem('jwt', newToken);
    setToken(newToken);
  };

  const handleLogout = () => {
    localStorage.removeItem('jwt');
    setToken('');
  };

  const handleSessionExpired = () => {
    handleLogout();
  };

  // If not logged in, show login page
  if (!token) {
    return (
      <Routes>
        <Route path="/login" element={<Login onLogin={handleLogin} />} />
        <Route path="*" element={<Navigate to="/login" />} />
      </Routes>
    );
  }

  return (
    <div className="app-container">
      <button 
        className="menu-toggle" 
        onClick={(e) => {
          e.stopPropagation();
          setIsMenuOpen(!isMenuOpen);
        }}
        aria-label="Toggle menu"
      >
        ☰
      </button>
      
      <div 
        className={`menu-overlay ${isMenuOpen ? 'open' : ''}`}
        onClick={() => setIsMenuOpen(false)}
      />
      
      <div className={`side-menu-container ${isMenuOpen ? 'open' : ''}`}>
        <SideMenu onLogout={handleLogout} closeMenu={() => setIsMenuOpen(false)} />
      </div>
      
      <div className="content">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route 
            path="/combo-search" 
            element={<SearchPage 
            token={token} 
            onSessionExpired={handleSessionExpired}/>} 
          />
          <Route 
            path="/pattern-search" 
            element={<PatternSearch />} 
          />
          <Route 
            path="/combo-generate" 
            element={
              <GridSelector 
                token={token} 
                onSessionExpired={handleSessionExpired} 
              />
            } 
          />
          <Route 
            path="/combo-update" 
            element={
              <ComboUpdatePage 
                token={token} 
                onSessionExpired={handleSessionExpired} 
              />
            }
          />
          <Route 
            path="/n3-search" 
            element={<N3SearchPage 
              token={token} 
              onSessionExpired={handleSessionExpired}/>} 
          />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </div>
    </div>
  );
};

// Main App component with Router
function App() {
  return (
    <Router>
      <AppContent />
    </Router>
  );
}

export default App;
