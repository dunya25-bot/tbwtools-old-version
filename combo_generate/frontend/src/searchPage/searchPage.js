// In App.js
import React, { useState, useEffect } from 'react';
import WeekGridModal from './components/WeekGridModal';
import YearGridModal from './components/YearGridModal';
import './searchPage.css';
import Grid from './components/Grid';
import SearchType from './components/SearchType';
import ReactJson from 'react-json-view';

function App(props) {
  const [grid, setGrid] = useState(
    Array(20).fill().map(() => Array(20).fill(''))
  );
  
  const [searchResults, setSearchResults] = useState(null);
  const [startWeek, setStartWeek] = useState('');
  const [endWeek, setEndWeek] = useState('');
  const [isStartWeekModalOpen, setIsStartWeekModalOpen] = useState(false);
  const [isEndWeekModalOpen, setIsEndWeekModalOpen] = useState(false);

  const currentYear = new Date().getFullYear();
  const [startYear, setStartYear] = useState(currentYear);
  const [endYear, setEndYear] = useState(currentYear);
  const [isStartYearModalOpen, setIsStartYearModalOpen] = useState(false);
  const [isEndYearModalOpen, setIsEndYearModalOpen] = useState(false);

  const weekMappings = [
    { title: 'Previous Year Weeks', db_start: 1,  db_end: 12, ui_start: 13, ui_end: 24 },
    { title: 'Current Year Weeks',  db_start: 13, db_end: 36, ui_start: 1,  ui_end: 24 },
    { title: 'Next Year Weeks',     db_start: 37, db_end: 48, ui_start: 1,  ui_end: 12 }
  ];

  const getWeekDisplay = (dbWeek) => {
    if (!dbWeek) return '';
    for (const section of weekMappings) {
      if (dbWeek >= section.db_start && dbWeek <= section.db_end) {
        const ui_week = section.ui_start + (dbWeek - section.db_start);
        return `${section.title.split(' ')[0]} - Week ${ui_week}`;
      }
    }
    return '';
  };

  const [inputOrder, setInputOrder] = useState([]);
  const [selectedCell, setSelectedCell] = useState(null);
  
  const [isSearching, setIsSearching] = useState(false);
  
  const [options, setOptions] = useState({
    normal: true,
    powerDigits: false,
    horoscopeDigits: false,
    isComboSearch: true,
    roundNumber: false,
  });
  
  const [signature, setSignature] = useState('');
  
  const handleSignatureChange = (e) => {
    setSignature(e.target.value);
  };

  const [comboNumberList, setComboNumberList] = useState([]);
  const [selectedComboNumbers, setSelectedComboNumbers] = useState([]);

  useEffect(() => {
    const fetchComboNumberList = async () => {
      try {
        const API_URL = process.env.REACT_APP_API_KEY;
        const token = localStorage.getItem('jwt');
        const response = await fetch(`${API_URL}/get-comboNumber-list`, {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });
        if (response.ok) {
          const data = await response.json();
          setComboNumberList(data);
        } else {
          setComboNumberList([]);
        }
      } catch (err) {
        setComboNumberList([]);
      }
    };
    fetchComboNumberList();
  }, []);

  const handleComboNumberChange = (e) => {
    const { value, checked } = e.target;
    setSelectedComboNumbers(prev =>
      checked ? [...prev, value] : prev.filter(item => item !== value)
    );
  };

  const handleCellSelect = (row, col) => {
    setSelectedCell({ row, col });
  };

  const handleCellUpdate = (row, col, value) => {
    const newGrid = [...grid];
    newGrid[row][col] = value;
    setGrid(newGrid);

    setInputOrder(prev => {
      if (value.trim() === '') {
        return prev.filter(([r, c]) => !(r === row && c === col));
      }
      const existingIndex = prev.findIndex(([r, c]) => r === row && c === col);
      if (existingIndex >= 0) {
        const newOrder = prev.filter((_, i) => i !== existingIndex);
        return [...newOrder, [row, col]];
      }
      return [...prev, [row, col]];
    });
  };

  const handleOptionChange = (e) => {
    const { name, value, type, checked } = e.target;
    
    setOptions(prev => {
      if (type === 'checkbox') {
        return { ...prev, [name]: checked };
      }
      return { ...prev, [name]: type === 'number' ? parseInt(value) : value };
    });
  };

  const handleSearch = async () => {
    setIsSearching(true);
    try {
        const invalidInputs = [];
        grid.forEach((row, rowIndex) => {
          row.forEach((cell, colIndex) => {
            if (cell && cell.length !== 1) {
              invalidInputs.push({ value: cell, row: rowIndex, col: colIndex });
            }
          });
        });

        if (invalidInputs.length > 0) {
          const errorMessage = invalidInputs
            .map(({ value, row, col }) => `- "${value}" at row ${row + 1}, column ${col + 1} (must be 1 digits)`)
            .join('\n');
          alert(`Please enter exactly only 1-digit.\n\nInvalid inputs:\n${errorMessage}`);
          return;
        }

        const searchData = inputOrder.map(([row, col]) => ({
          searchNum: grid[row][col],
          x: row,
          y: col
        }));
        
        const API_URL = process.env.REACT_APP_API_KEY;
        const token = localStorage.getItem('jwt');

        const response = await fetch(`${API_URL}/search`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`
          },
          body: JSON.stringify({
            searchData,
            options: {
                ...options,
                start_week: startWeek,
                end_week: endWeek,
                start_year: startYear,
                end_year: endYear,
                comboNumberList: selectedComboNumbers,
                signature: signature,
            }
          }),
        });

        if (response.status === 401) {
          props.onSessionExpired();
          return;
        }
    
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
    
        const data = await response.json();
        setSearchResults(data);
    } catch (error) {
      alert('Failed to send data to server. Please check console for details.');
      setSearchResults({ error: error.message });
    } finally {
      setIsSearching(false);
    }
  };

  const handleClear = () => {
    setGrid(Array(20).fill().map(() => Array(20).fill('')));
    setInputOrder([]);
    setSelectedCell(null);
    setIsSearching(false);
    setSearchResults(null);
    setSignature('');
  };

  return (
    <div className="App">
      <div className="main-content"> 
        <div className="left-content">
          <SearchType 
            options={options} 
            onOptionChange={handleOptionChange}
            startYear={startYear}
            endYear={endYear}
            onStartYearSelectClick={() => setIsStartYearModalOpen(true)}
            onEndYearSelectClick={() => setIsEndYearModalOpen(true)}
            startWeek={startWeek}
            endWeek={endWeek}
            onStartWeekSelectClick={() => setIsStartWeekModalOpen(true)}
            onEndWeekSelectClick={() => setIsEndWeekModalOpen(true)}
            comboNumberList={comboNumberList}
            selectedComboNumbers={selectedComboNumbers}
            onComboNumberChange={handleComboNumberChange}
            signature={signature}
            onSignatureChange={handleSignatureChange}
          />
        </div>

        <div className="vertical-content">
          <div className="horizontal-content">
            <div className="grid-wrapper">
              <Grid 
                grid={grid}
                selectedCell={selectedCell}
                onCellSelect={handleCellSelect}
                onCellUpdate={handleCellUpdate}
              />
            </div>
            <div className="search-controls">
              <button className="search-button" onClick={handleSearch} disabled={isSearching}>
                {isSearching ? 'Searching...' : 'Search Number'}
              </button>

              <button className="clear-button" onClick={handleClear} disabled={isSearching}>
                Clear
              </button>
            </div>


          </div>
          <div className="results-container">
              <div className="results-header">
                <h3>Search Results</h3>
                <button 
                  className="copy-button"
                  onClick={() => {
                    if (searchResults) {
                      navigator.clipboard.writeText(JSON.stringify(searchResults, null, 2));
                    }
                  }}
                  disabled={!searchResults}
                >
                  Copy JSON
                </button>
              </div>
              <div className="json-viewer">
                {searchResults ? (
                  <ReactJson
                    src={searchResults}
                    theme="monokai"
                    displayDataTypes={false}
                    collapsed={false}
                    collapseStringsAfterLength={50}
                    enableClipboard={true} 
                    iconStyle="circle" 
                    style={{
                      padding: '10px',
                      borderRadius: '4px',
                      height: '100%',
                      overflow: 'auto',
                    }}
                    name={null}
                    onSelect={true}
                  />
                ) : (
                  <div className="empty-state">Search results will appear here...</div>
                )}
              </div>
          </div>
        </div>
      </div>
      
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
    </div>
  );
}

export default App;