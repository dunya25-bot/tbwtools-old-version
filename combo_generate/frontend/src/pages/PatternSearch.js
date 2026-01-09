import React, { useState } from 'react';
import '../searchPage/searchPage.css';
import YearGridModal from '../searchPage/components/YearGridModal';
import WeekGridModal from '../searchPage/components/WeekGridModal';

const PatternSearch = () => {
  const [gridData, setGridData] = useState([]);
  const [rowIndices, setRowIndices] = useState([]);
  const [startYear, setStartYear] = useState('');
  const [endYear, setEndYear] = useState('');
  const [startWeek, setStartWeek] = useState('');
  const [endWeek, setEndWeek] = useState('');
  const [loading, setLoading] = useState(false);
  const [selectedCells, setSelectedCells] = useState([]); // {row, col, value}
  const currentYear = new Date().getFullYear();
  const [isStartYearModalOpen, setIsStartYearModalOpen] = useState(false);
  const [isEndYearModalOpen, setIsEndYearModalOpen] = useState(false);
  const [isStartWeekModalOpen, setIsStartWeekModalOpen] = useState(false);
  const [isEndWeekModalOpen, setIsEndWeekModalOpen] = useState(false);
  const [isComboMode, setIsComboMode] = useState(true);
  const [selectedComboList, setSelectedComboList] = useState([]);
  const [selectedPatternList, setSelectedPatternList] = useState([]);
  const [searching, setSearching] = useState(false);
  const [patternJsonViews, setPatternJsonViews] = useState({});

  

  const weekMappings = [
    { title: 'Previous Year Weeks', db_start: 1,  db_end: 12, ui_start: 13, ui_end: 24 },
    { title: 'Current Year Weeks',  db_start: 13, db_end: 36, ui_start: 1,  ui_end: 24 },
    { title: 'Next Year Weeks',     db_start: 37, db_end: 48, ui_start: 1,  ui_end: 12 }
  ];

  // Helper to generate column headers (years)
  const getColumnHeaders = () => {
    if (!gridData.length || !startYear || !endYear) return [];
    const start = parseInt(startYear, 10);
    const end = parseInt(endYear, 10);
    const count = gridData[0].length;
    // If years are not continuous, just use indices
    if (end - start + 1 === count) {
      return Array.from({ length: count }, (_, i) => start + i);
    }
    return Array.from({ length: count }, (_, i) => i + 1);
  };

  const columnHeaders = getColumnHeaders();

  // Helper to generate week indices for the rows
  const getWeekIndices = () => {
    if (!startWeek || !endWeek) return [];
    const start = parseInt(startWeek, 10);
    const end = parseInt(endWeek, 10);
    // If start > end, return empty (or handle wrap-around if needed)
    if (isNaN(start) || isNaN(end) || start > end) return [];
    return Array.from({ length: end - start + 1 }, (_, i) => start + i);
  };
  const weekIndices = getWeekIndices();

  const handleApply = async () => {
    setLoading(true);
    setSelectedCells([]); // Clear selection on new search
    setSelectedComboList([]); // Reset combo list
    setSelectedPatternList([]); // Reset pattern list
    console.log('Combo cleared:', selectedComboList, 'Pattern cleared:', selectedPatternList);
    try {
      const API_URL = process.env.REACT_APP_API_KEY;
      const token = localStorage.getItem('jwt');
      const params = new URLSearchParams({
        start_year: startYear,
        end_year: endYear,
        start_week: startWeek,
        end_week: endWeek
      });
      const response = await fetch(`${API_URL}/get_n3_result?${params.toString()}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (response.ok) {
        const data = await response.json();
        setGridData(data.n3_result);
        setRowIndices(data.row_indexs || []);
      } else {
        setGridData([]);
        setRowIndices([]);
      }
    } catch (err) {
      setGridData([]);
    }
    setLoading(false);
  };

  // Handle cell selection
  const handleCellClick = (rowIdx, colIdx) => {
    const value = gridData[rowIdx][colIdx];
    const year = columnHeaders[colIdx];
    const cellKey = `${rowIdx}-${colIdx}`;
    const cellData = { key: cellKey, row: rowIdx, col: colIdx, value, year };
    if (isComboMode) {
      setSelectedComboList(prev => {
        const exists = prev.find(cell => cell.key === cellKey);
        if (exists) {
          return prev.filter(cell => cell.key !== cellKey);
        } else {
          return [...prev, cellData];
        }
      });
    } else {
      setSelectedPatternList(prev => {
        const exists = prev.find(cell => cell.key === cellKey);
        if (exists) {
          return prev.filter(cell => cell.key !== cellKey);
        } else {
          return [...prev, cellData];
        }
      });
    }
  };

  // Sort selected cells by column then row, matching GridSelector.js
  const sortedCombo = [...selectedComboList].sort((a, b) => {
    const colDiff = a.col - b.col;
    return colDiff !== 0 ? colDiff : a.row - b.row;
  });
  const sortedPattern = [...selectedPatternList].sort((a, b) => {
    const colDiff = a.col - b.col;
    return colDiff !== 0 ? colDiff : a.row - b.row;
  });

  // Toggle button handler
  const handleToggle = () => {
    setIsComboMode((prev) => !prev);
  };

  // Search Pattern handler
  const handleSearchPattern = async () => {
    if (selectedComboList.length === 0 || selectedPatternList.length === 0) {
      alert('Please select at least one combo and one pattern.');
      return;
    }
    setSearching(true);
    try {
      const API_URL = process.env.REACT_APP_API_KEY;
      const token = localStorage.getItem('jwt');
      const response = await fetch(`${API_URL}/combo-pattern-search`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          selected_combo_list: selectedComboList,
          selected_pattern_list: selectedPatternList,
          data_range :{
            start_year: startYear,
            end_year: endYear,
            start_week: startWeek,
            end_week: endWeek
          }
        })
      });
      if (!response.ok) {
        throw new Error('Pattern search failed');
      }
      const data = await response.json();
      console.log('Pattern search response:', data);
      const resultDict = data.result_dict || {};
      const stringKeyed = {};
      Object.keys(resultDict).forEach(k => {
        stringKeyed[String(k)] = resultDict[k];
      });
      setPatternJsonViews(stringKeyed);
      console.log('Set patternJsonViews:', data.result_dict || {});
      alert('Pattern search successful!');
      // Save the 7-keyed object to state (extract result_dict)
      // setPatternJsonViews(data.result_dict || {}); // This line is now handled by the new_code
      // Optionally: handle/display data
    } catch (err) {
      alert('Pattern search failed: ' + err.message);
    }
    setSearching(false);
  };

  return (
    <div className="App">
      <div className="main-content">
        <div className="horizontal-content">

          <div style={{ display: 'flex', gap: 16, marginBottom: 24 }}>
            <div>
              <label>Start Year:</label>
              <button onClick={() => setIsStartYearModalOpen(true)}>
                {startYear ? startYear : 'Select Start Year'}
              </button>
            </div>
            <div>
              <label>End Year:</label>
              <button onClick={() => setIsEndYearModalOpen(true)}>
                {endYear ? endYear : 'Select End Year'}
              </button>
            </div>
            <div>
              <label>Start Week:</label>
              <button onClick={() => setIsStartWeekModalOpen(true)}>
                {startWeek ? startWeek : 'Select Start Week'}
              </button>
            </div>
            <div>
              <label>End Week:</label>
              <button onClick={() => setIsEndWeekModalOpen(true)}>
                {endWeek ? endWeek : 'Select End Week'}
              </button>
            </div>
            <button className="search-button" onClick={handleApply} disabled={loading}>
              {loading ? 'Loading...' : 'Apply'}
            </button>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <button
                type="button"
                onClick={handleToggle}
                style={{
                  background: isComboMode ? 'var(--primary-color)' : '#eee',
                  color: isComboMode ? '#fff' : '#333',
                  border: 'none',
                  borderRadius: '20px 0 0 20px',
                  padding: '8px 20px',
                  fontWeight: 'bold',
                  cursor: 'pointer',
                  outline: 'none',
                  transition: 'background 0.2s',
                }}
              >
                Combo Search
              </button>
              <button
                type="button"
                onClick={handleToggle}
                style={{
                  background: !isComboMode ? 'var(--primary-color)' : '#eee',
                  color: !isComboMode ? '#fff' : '#333',
                  border: 'none',
                  borderRadius: '0 20px 20px 0',
                  padding: '8px 20px',
                  fontWeight: 'bold',
                  cursor: 'pointer',
                  outline: 'none',
                  transition: 'background 0.2s',
                }}
              >
                Pattern Search
              </button>
              <button
                type="button"
                className="search-button"
                style={{ marginLeft: 16, minWidth: 140 }}
                onClick={handleSearchPattern}
                disabled={searching}
              >
                {searching ? 'Searching...' : 'Search Pattern'}
              </button>
            </div>
          </div>
          <div style={{ display: 'flex', gap: 24 }}>
            <div className="pattern-table-container">
              {Array.isArray(gridData) && gridData.length > 0 ? (
                <table className="pattern-table">
                  <thead>
                    <tr>
                      <th>No.</th>
                      {columnHeaders.map((header, i) => (
                        <th key={i}>{header}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {gridData.map((row, rowIdx) => (
                      <tr key={rowIdx}>
                        <td className="pattern-table-row-header">{rowIndices[rowIdx]}</td>
                        {row.map((cell, colIdx) => {
                          const cellKey = `${rowIdx}-${colIdx}`;
                          const isSelected = isComboMode
                            ? selectedComboList.some(sel => sel.key === cellKey)
                            : selectedPatternList.some(sel => sel.key === cellKey);
                          return (
                            <td
                              key={colIdx}
                              className={
                                (cell ? 'pattern-cell-filled ' : '') + (isSelected ? 'pattern-cell-selected' : '')
                              }
                              onClick={() => handleCellClick(rowIdx, colIdx)}
                              style={{ cursor: 'pointer' }}
                            >
                              {cell}
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <div style={{ color: '#888', textAlign: 'center', marginTop: 40 }}>No data to display.</div>
              )}
            </div>
            <div style={{ minWidth: 260 }}>
                <div className="horizontal-results-container">
                    <div className="combo-results-container">
                        <div className="combo-results-header">
                            <h3>Selected Combo</h3>
                        </div>
                        <div className="json-viewer">
                          {sortedCombo.length > 0 ? (
                            <ol>
                              {sortedCombo.map((cell, idx) => (
                                <li key={cell.key}>
                                  {cell.value}, {cell.year}, Row {cell.row + 1}, Col {cell.col + 1}
                                </li>
                              ))}
                            </ol>
                          ) : (
                            <div className="empty-state">No combo is selected.</div>
                          )}
                        </div>
                    </div>
                    <div className="pattern-results-container">
                        <div className="pattern-results-header">
                          <h3>Pattern Results</h3>
                        </div>
                        <div className="json-viewer">
                          {sortedPattern.length > 0 ? (
                            <ol>
                              {sortedPattern.map((cell, idx) => (
                                <li key={cell.key}>
                                  {cell.value}, {cell.year}, Row {cell.row + 1}, Col {cell.col + 1}
                                </li>
                              ))}
                            </ol>
                          ) : (
                            <div className="empty-state">Pattern is selected.</div>
                          )}
                        </div>
                    </div>
                </div>
              
            </div>

            
          </div>

          <div style={{ display: 'flex', gap: 24, marginTop: 32, justifyContent: 'center' }}>
            {['100', '010', '001', '110', '101', '011', '111'].map((key) => (
              <div
                key={key}
                style={{
                  border: '2px solid red',
                  borderRadius: 8,
                  width: 160,
                  minHeight: 160,
                  maxHeight: 220,
                  overflow: 'auto',
                  padding: 8,
                  background: '#fff',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'stretch',
                  position: 'relative'
                }}
              >
                <div style={{ fontWeight: 'bold', marginBottom: 4 }}>{key}</div>
                <pre style={{ fontSize: 12, margin: 0, flex: 1, wordBreak: 'break-all' }}>
                  {patternJsonViews[key] ? JSON.stringify(patternJsonViews[key], null, 2) : 'No data'}
                </pre>
                <button
                  style={{
                    marginTop: 8,
                    fontSize: 12,
                    padding: '2px 8px',
                    alignSelf: 'flex-end',
                    cursor: 'pointer'
                  }}
                  onClick={() => {
                    navigator.clipboard.writeText(
                      patternJsonViews[key] ? JSON.stringify(patternJsonViews[key], null, 2) : ''
                    );
                  }}
                >
                  Copy
                </button>
              </div>
            ))}
          </div>
        </div>

      </div>
      <YearGridModal
        isOpen={isStartYearModalOpen}
        onClose={() => setIsStartYearModalOpen(false)}
        onApply={(year) => { setStartYear(year); setIsStartYearModalOpen(false); }}
        title="Select Start Year"
        startYear={1969}
        endYear={currentYear}
        selectedYear={startYear}
        disabledYear={null}
      />
      <YearGridModal
        isOpen={isEndYearModalOpen}
        onClose={() => setIsEndYearModalOpen(false)}
        onApply={(year) => { setEndYear(year); setIsEndYearModalOpen(false); }}
        title="Select End Year"
        startYear={1969}
        endYear={currentYear}
        selectedYear={endYear}
        disabledYear={startYear}
      />
      <WeekGridModal
        isOpen={isStartWeekModalOpen}
        onClose={() => setIsStartWeekModalOpen(false)}
        onApply={(week) => { setStartWeek(week); setIsStartWeekModalOpen(false); }}
        title="Select Start Week"
        weekMappings={weekMappings}
        selectedWeek={startWeek}
        disabledWeek={null}
      />
      <WeekGridModal
        isOpen={isEndWeekModalOpen}
        onClose={() => setIsEndWeekModalOpen(false)}
        onApply={(week) => { setEndWeek(week); setIsEndWeekModalOpen(false); }}
        title="Select End Week"
        weekMappings={weekMappings}
        selectedWeek={endWeek}
        disabledWeek={startWeek}
      />

    </div>
  );
}

export default PatternSearch; 