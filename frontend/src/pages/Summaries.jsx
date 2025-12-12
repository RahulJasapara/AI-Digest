import React from 'react';
import PaperViewer from '../components/PaperViewer';
import './Summaries.css';

const Summaries = ({ paper, onBack }) => {
  return (
    <div className="summaries-page">
      <PaperViewer paper={paper} onBack={onBack} />
    </div>
  );
};

export default Summaries;

