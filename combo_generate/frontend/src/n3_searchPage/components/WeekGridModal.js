import React, { useState, useEffect } from 'react';
import './WeekGridModal.css';

const WeekGridModal = ({ isOpen, onClose, onApply, title, weekMappings, selectedWeek, disabledWeek }) => {
  const [tempSelectedWeek, setTempSelectedWeek] = useState(selectedWeek);

  useEffect(() => {
    setTempSelectedWeek(selectedWeek);
  }, [selectedWeek, isOpen]);

  if (!isOpen) return null;

  const handleApply = () => {
    onApply(tempSelectedWeek);
    onClose();
  };

  return (
    <div className="modal-overlay">
      <div className="modal-content">
        <div className="modal-header">
          <h2>{title}</h2>
        </div>
        <div className="modal-body">
          {weekMappings.map(section => (
            <div key={section.title} className="week-section">
              <h4>{section.title}</h4>
              <div className="week-grid">
                {Array.from({ length: section.ui_end - section.ui_start + 1 }, (_, i) => {
                  const ui_week = section.ui_start + i;
                  const db_week = section.db_start + (ui_week - section.ui_start);
                  const isSelected = tempSelectedWeek === db_week;
                  const isDisabled = disabledWeek && db_week < disabledWeek;
                  return (
                    <div
                      key={db_week}
                      className={`chip ${isSelected ? 'selected' : ''} ${isDisabled ? 'disabled' : ''}`}
                      onClick={() => !isDisabled && setTempSelectedWeek(db_week)}
                    >
                      {ui_week}
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
        <div className="modal-footer">
          <button onClick={onClose} className="btn-cancel">Cancel</button>
          <button onClick={handleApply} className="btn-apply">Apply</button>
        </div>
      </div>
    </div>
  );
};

export default WeekGridModal;
