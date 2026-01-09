import React, { useState, useEffect } from 'react';
import './ComboUpdatePage.css';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_KEY;

const getComboList = async (token) => {
  const response = await fetch(`${API_URL}/get-combo-list`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  });
  if (!response.ok) {
    throw new Error('Network response was not ok');
  }
  return response.json();
};

const ComboUpdatePage = ({ token, onSessionExpired }) => {
  const [comboList, setComboList] = useState([]);
  const [selectedCombos, setSelectedCombos] = useState(new Set());

  useEffect(() => {
    const fetchCombos = async () => {
      try {
        const data = await getComboList(token);
        setComboList(data);
        // Set default selected combos
        const defaultSelected = new Set();
        data.forEach(combo => {
     
            defaultSelected.add(combo);
          
        });
        setSelectedCombos(defaultSelected);
      } catch (error) {
        if (error.response && error.response.status === 401) {
          onSessionExpired();
        } else {
          console.error('Error fetching combo list:', error);
        }
      }
    };

    fetchCombos();
  }, [token, onSessionExpired]);

  const handleComboClick = (combo) => {
    setSelectedCombos(prevSelected => {
      const newSelected = new Set(prevSelected);
      if (newSelected.has(combo)) {
        newSelected.delete(combo);
      } else {
        newSelected.add(combo);
      }
      return newSelected;
    });
  };

  const handleUpdateClick = async () => {
    try {
      const response = await fetch(`${API_URL}/generate-all-combo`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ combo_list: Array.from(selectedCombos) })
      });
      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(errorText || 'Failed to generate combos');
      }
      const result = await response.json();
      alert('Combos updated successfully!\n' + JSON.stringify(result));
    } catch (error) {
      alert('Failed to update combos: ' + error.message);
    }
  };


  const parseComboName = (combo) => {
    return combo;
  };

  return (
    <div className="combo-update-container">
      <h2>Select Combos Name to Update</h2>
      <div className="combo-grid">
        {comboList.map(combo => (
          <div
            key={combo}
            className={`chip ${selectedCombos.has(combo) ? 'selected' : ''}`}
            onClick={() => handleComboClick(combo)}
          >
            {parseComboName(combo)}
          </div>
        ))}
      </div>
      <button className="update-button" onClick={handleUpdateClick}>
        Update Selected Combos
      </button>
    </div>
  );
};

export default ComboUpdatePage;
