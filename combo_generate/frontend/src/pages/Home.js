import React from 'react';
import '../styles/Home.css';

const Home = () => {
  return (
    <div className="home-container">
      <h1>Welcome to Thai Lottery Combo System</h1>
      <div className="features">
        <div className="feature-card">
          <h3>🎲 Combo Generate</h3>
          <p>Generate lottery number combinations based on your selected patterns.</p>
        </div>
        <div className="feature-card">
          <h3>🔍 Combo Search</h3>
          <p>Search and analyze existing lottery number combinations.</p>
        </div>
      </div>
    </div>
  );
};

export default Home;
