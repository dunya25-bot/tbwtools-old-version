import React from 'react';
import '../searchPage.css';

const SearchType = ({ 
  options, 
  onOptionChange, 
  startYear, 
  endYear, 
  onStartYearSelectClick, 
  onEndYearSelectClick,
  startWeek,
  endWeek,
  onStartWeekSelectClick,
  onEndWeekSelectClick,
  comboNumberList = [],
  selectedComboNumbers = [],
  onComboNumberChange = () => {},
  signature = '',
  onSignatureChange = () => {},
}) => {

  return (
    <div className="search-type">
      <h3>Combo Search Options</h3>
      <div className="options">
        <div className='searchOption-group'>
          <div className='date-range-group'>
            <div className="year-selection-container">
              <div className="year-select-buttons">
                <button onClick={onStartYearSelectClick} className="year-select-button">
                  {startYear ? `From: ${startYear}` : 'Select Start Year'}
                </button>
                <button onClick={onEndYearSelectClick} className="year-select-button">
                  {endYear ? `To: ${endYear}` : 'Select End Year'}
                </button>
              </div>
            </div>
            <div className="week-selection-container">
              <div className="week-select-buttons">
                <button onClick={onStartWeekSelectClick} className="week-select-button">
                  {startWeek ? `From: ${startWeek}` : 'Select Start Week'}
                </button>
                <button onClick={onEndWeekSelectClick} className="week-select-button">
                  {endWeek ? `To: ${endWeek}` : 'Select End Week'}
                </button>
              </div>
            </div>
          </div>
          <label>
            <input
              type="checkbox"
              name="normal"
              checked={options.normal}
              onChange={onOptionChange}
            />
            Normal
          </label>
          <label>
            <input
              type="checkbox"
              name="powerDigits"
              checked={options.powerDigits}
              onChange={onOptionChange}
            />
            Power Digits
          </label>
          <label>
            <input
              type="checkbox"
              name="horoscopeDigits"
              checked={options.horoscopeDigits}
              onChange={onOptionChange}
            />
            Horoscope Digits
          </label>
        </div>

        <div className='comboNumber-group'>
          {comboNumberList && comboNumberList.length > 0 && (
            <div style={{marginTop: 10}}>
              <span style={{fontWeight: 'bold', marginBottom: 4, display: 'block'}}>Combo Numbers:</span>
              <div className="searchOption-group">
                {comboNumberList.map((item) => (
                  <label key={item}>
                    <input
                      type="checkbox"
                      value={item}
                      checked={selectedComboNumbers.includes(item)}
                      onChange={onComboNumberChange}
                    />
                    {item}
                  </label>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className='sig-group'>
          <div className='signature-input-container'>
            <label>Signature:</label>
            <input
              type='text'
              className='signature-input'
              value={signature}
              onChange={onSignatureChange}
              placeholder='Enter signature...'
            />
          </div>
        </div>
      </div>
    </div>
  );
};

export default SearchType;