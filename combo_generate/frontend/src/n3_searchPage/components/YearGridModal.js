import React, { useState, useEffect } from 'react';
import './YearGridModal.css';

const YearGridModal = ({ isOpen, onClose, onApply, title, startYear, endYear, selectedYear, disabledYear }) => {
  const [tempSelectedYear, setTempSelectedYear] = useState(selectedYear);

  useEffect(() => {
    setTempSelectedYear(selectedYear);
  }, [selectedYear]);

  if (!isOpen) return null;

  const handleApply = () => {
    onApply(tempSelectedYear);
    onClose();
  };

  const years = [];
  for (let i = startYear; i <= endYear; i++) {
    years.push(i);
  }

  return (
    <div className="modal-overlay">
      <div className="modal-content">
        <div className="modal-header">
          <h2>{title}</h2>
        </div>
        <div className="year-grid">
          {years.map(year => {
            const isSelected = tempSelectedYear === year;
            const isDisabled = disabledYear && year < disabledYear;
            return (
              <div
                key={year}
                className={`chip ${isSelected ? 'selected' : ''} ${isDisabled ? 'disabled' : ''}`}
                onClick={() => !isDisabled && setTempSelectedYear(year)}
              >
                {year}
              </div>
            );
          })}
        </div>
        <div className="modal-footer">
          <button onClick={onClose} className="btn-cancel">Cancel</button>
          <button onClick={handleApply} className="btn-apply">Apply</button>
        </div>
      </div>
    </div>
  );
};

export default YearGridModal;
