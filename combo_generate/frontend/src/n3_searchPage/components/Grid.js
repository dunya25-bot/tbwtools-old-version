// src/components/Grid.js
import React, { useEffect } from 'react';
import '../n3_searchPage.css';

const Grid = ({ grid, selectedCell, onCellSelect, onCellUpdate }) => {
  // Handle keyboard input
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (!selectedCell) return;

      const { row, col } = selectedCell;
      
      if ((e.key >= '0' && e.key <= '9') || e.key === '_' || e.key === '*') {
        // Append number to current cell value (max 3 digits)
        const currentValue = grid[row][col] || '';
        const newValue = (currentValue + e.key).slice(0, 3);
        onCellUpdate(row, col, newValue);
      } else if (e.key === 'Backspace' || e.key === 'Delete') {
        // Clear the cell
        onCellUpdate(row, col, '');
      } else if (e.key === 'ArrowUp' && row > 0) {
        onCellSelect(row - 1, col);
      } else if (e.key === 'ArrowDown' && row < 19) {
        onCellSelect(row + 1, col);
      } else if (e.key === 'ArrowLeft' && col > 0) {
        onCellSelect(row, col - 1);
      } else if (e.key === 'ArrowRight' && col < 19) {
        onCellSelect(row, col + 1);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [selectedCell, grid, onCellUpdate, onCellSelect]);

  return (
    <div className="grid-container" tabIndex="0">
      {grid.map((row, rowIndex) => (
        <div key={rowIndex} className="grid-row">
          {row.map((cell, colIndex) => (
            <div
              key={`${rowIndex}-${colIndex}`}
              className={`grid-cell ${
                selectedCell?.row === rowIndex && selectedCell?.col === colIndex ? 'selected' : ''
              }`}
              onClick={() => onCellSelect(rowIndex, colIndex)}
              style={{
                '--row': rowIndex,
                '--col': colIndex
              }}
            >
              {cell}
            </div>
          ))}
        </div>
      ))}
    </div>
  );
};

export default Grid;