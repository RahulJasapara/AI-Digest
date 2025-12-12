import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Home from './pages/Home';
import Summaries from './pages/Summaries';
import './App.css';

function App() {
  const [selectedPaper, setSelectedPaper] = useState(null);

  const handlePaperSelect = (paper) => {
    setSelectedPaper(paper);
  };

  const handleBack = () => {
    setSelectedPaper(null);
  };

  return (
    <Router>
      <div className="app">
        <Routes>
          <Route
            path="/"
            element={
              selectedPaper ? (
                <Navigate to="/summaries" replace />
              ) : (
                <Home onPaperSelect={handlePaperSelect} />
              )
            }
          />
          <Route
            path="/summaries"
            element={
              selectedPaper ? (
                <Summaries paper={selectedPaper} onBack={handleBack} />
              ) : (
                <Navigate to="/" replace />
              )
            }
          />
        </Routes>
      </div>
    </Router>
  );
}

export default App;

