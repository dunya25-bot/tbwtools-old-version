import React, { useState, useMemo, useEffect } from "react";
import "./GridSelector.css";

// Constant grid data moved to frontend
const GRID_DATA = [
  ["090","091","092","093","094","095","096","097","098","099"],
  ["181","182","183","184","185","186","187","188","189","190"],
  ["271","272","273","274","275","276","277","278","279","280"],
  ["361","362","363","364","365","366","367","368","369","370"],
  ["451","452","453","454","455","456","457","458","459","460"],
  ["541","542","543","544","545","546","547","548","549","550"],
  ["631","632","633","634","635","636","637","638","639","640"],
  ["721","722","723","724","725","726","727","728","729","730"],
  ["811","812","813","814","815","816","817","818","819","820"],
  ["901","902","903","904","905","906","907","908","909","910"],  
];

// Import Google Fonts
const link = document.createElement('link');
link.href = 'https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap';
link.rel = 'stylesheet';
document.head.appendChild(link);

function GridSelector(props) {
  const [selections, setSelections] = useState([]);
  const [combos, setCombos] = useState([]);
  const [isGenerating, setIsGenerating] = useState(false);

  const [isStartGenerating, setIsStartGenerating] = useState(false);

  const backendUrl = process.env.REACT_APP_API_KEY;
  // Get token from localStorage
  const token = localStorage.getItem('jwt');

  // Load saved selections from localStorage on mount
  useEffect(() => {
    const savedSelections = localStorage.getItem('selections');
    if (savedSelections) {
      setSelections(JSON.parse(savedSelections));
    }
  }, []);

  // Sort selections by column then row
  const sortedSelections = useMemo(() => {
    return [...selections].sort((a, b) => {
      const colDiff = a.location[1] - b.location[1];
      return colDiff !== 0 ? colDiff : a.location[0] - b.location[0];
    });
  }, [selections]);

  const isSelected = (value) =>
    selections.some((s) => s.number === value);

  // Handle cell selection/deselection
  const handleCellClick = (value, rowIdx, colIdx) => {
    setSelections(prev => {
      const exists = prev.find(s => s.number === value);
      let updated;
      if (exists) {
        updated = prev.filter(s => s.number !== value);
      } else {
        updated = [...prev, { number: value, location: [rowIdx, colIdx], selectedAt: Date.now() }];
      }
      localStorage.setItem('selections', JSON.stringify(updated));
      return updated;
    });
  };

  // Generate combos using the backend
  const handleGenerateCombo = async () => {
    setIsGenerating(true);
    try {
      const response = await fetch(`${backendUrl}/combo`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify(sortedSelections),
      });

      if (response.status === 401) {
        props.onSessionExpired();
        return;
      }
      const data = await response.json();
      setCombos(data);
    } catch (error) {
      alert("Error generating combos");
    } finally {
      setIsGenerating(false);
    }
  };

  // Start combo generation (if you still need this endpoint)
  const handleStartComboGeneration = async () => {
    
    setIsStartGenerating(true);

    try {
      console.log("backendUrl : ",backendUrl)
      const response = await fetch(`${backendUrl}/start-combo-generation`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify(sortedSelections),
      });

      if (response.status === 401) {
        props.onSessionExpired();
        return;
      }
      const data = await response.json();
      alert(data.message);
    } catch (error) {
      alert("Error starting generation");
    } finally {
      setIsStartGenerating(false);
    }
  };

  return (
    <div className="App" style={{
      padding: "30px",
      fontFamily: "'Poppins', sans-serif",
      display: "flex",
      gap: "40px",
      maxWidth: "1400px",
      margin: "0 auto",
      minHeight: "100vh",
      backgroundColor: "var(--background)"
    }}>
      <div style={{
        backgroundColor: "white",
        padding: "25px",
        borderRadius: "12px",
        boxShadow: "0 4px 12px rgba(0,0,0,0.05)",
        flex: "0 0 400px"
      }}>
        <h2 style={{
          color: "#2d3748",
          marginBottom: "25px",
          fontSize: "1.8em",
          fontWeight: 600,
          borderBottom: "2px solid #e2e8f0",
          paddingBottom: "10px"
        }}>Combo Grid Selector</h2>
        <table style={{
          width: "100%",
          borderCollapse: "separate",
          borderSpacing: "5px"
        }}>
          <tbody>
            {GRID_DATA.map((row, rowIdx) => (
              <tr key={rowIdx}>
                {row.map((cell, colIdx) => {
                  const selectedNow = isSelected(cell);
                  return (
                    <td
                      key={colIdx}
                      onClick={() => handleCellClick(cell, rowIdx, colIdx)}
                      style={{
                        padding: "10px",
                        textAlign: "center",
                        cursor: "pointer",
                        borderRadius: "6px",
                        transition: "all 0.2s ease",
                        backgroundColor: selectedNow ? "#f0f4ff" : "#f8fafc",
                        color: "#2d3748",
                        fontWeight: selectedNow ? 600 : 400,
                        border: selectedNow 
                          ? "2px solid #4a6cf7" 
                          : "1px solid #e2e8f0",
                        boxShadow: selectedNow 
                          ? "0 2px 5px rgba(74, 108, 247, 0.2)" 
                          : "0 1px 2px rgba(0,0,0,0.05)",
                        position: "relative"
                      }}
                    >
                      <div style={{ position: "relative" }}>
                        {selectedNow && (
                          <div style={{
                            position: "absolute",
                            top: "-8px",
                            right: "-8px",
                            backgroundColor: "#4a6cf7",
                            color: "white",
                            borderRadius: "50%",
                            width: "20px",
                            height: "20px",
                            display: "flex",
                            alignItems: "center",
                            justifyContent: "center",
                            fontSize: "12px",
                            fontWeight: "bold"
                          }}>
                            {sortedSelections.findIndex(s => s.number === cell) + 1}
                          </div>
                        )}
                        {cell.split("").map((char, i) => {
                          const colors = selectedNow 
                            ? ["#ff6b6b", "#51cf66", "#4dabf7"]
                            : ["red", "green", "blue"];
                          return (
                            <span 
                              key={i} 
                              style={{ 
                                color: colors[i % colors.length],
                                fontWeight: selectedNow ? 600 : 400
                              }}
                            >
                              {char}
                            </span>
                          );
                        })}
                      </div>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>

        <h3 style={{
          color: "#4a5568",
          margin: "25px 0 15px 0",
          fontSize: "1.2em",
          fontWeight: 500
        }}>Selected Numbers (Sorted)</h3>
        <ul style={{
          listStyle: "none",
          padding: 0,
          margin: 0,
          display: "flex",
          flexWrap: "wrap",
          gap: "10px"
        }}>
          {sortedSelections.map((s, i) => (
            <li key={i} style={{
              backgroundColor: "#edf2f7",
              padding: "6px 12px",
              borderRadius: "20px",
              fontSize: "0.9em",
              color: "#2d3748"
            }}>
              {s.number} <span style={{ color: "#718096", fontSize: "0.85em" }}>({s.location[0]}, {s.location[1]})</span>
            </li>
          ))}
        </ul>
        
        <div style={{ 
          display: "flex", 
          gap: "16px", 
          marginTop: "30px",
          paddingTop: "20px",
          borderTop: "1px solid #e2e8f0"
        }}>
          <button
            onClick={handleGenerateCombo}
            disabled={isGenerating}
            style={{
              padding: "12px 24px",
              fontSize: "0.95em",
              backgroundColor: "#4a6cf7",
              color: "white",
              border: "none",
              borderRadius: "8px",
              cursor: "pointer",
              fontWeight: 500,
              transition: "all 0.2s ease",
              boxShadow: "0 2px 5px rgba(74, 108, 247, 0.3)"
            }}
          >
            {isGenerating ? 'Generating...' : 'Generate Combo'}
          </button>
          <button
            onClick={handleStartComboGeneration}
            disabled={isStartGenerating}
            style={{
              padding: "12px 24px",
              fontSize: "0.95em",
              backgroundColor: "#38a169",
              color: "white",
              border: "none",
              borderRadius: "8px",
              cursor: "pointer",
              fontWeight: 500,
              transition: "all 0.2s ease",
              boxShadow: "0 2px 5px rgba(56, 161, 105, 0.3)"
            }}
          >
            {isStartGenerating ? 'Start Combo Generation...' : 'Start Combo Generation'}
          </button>
        </div>
      </div>
     
      <div style={{
        flex: 1,
        backgroundColor: "white",
        padding: "25px",
        borderRadius: "12px",
        boxShadow: "0 4px 12px rgba(0,0,0,0.05)",
        overflowX: "auto"
      }}>
        {combos.length > 0 && (
          <>
            <h3 style={{
              color: "#2d3748",
              marginBottom: "20px",
              fontSize: "1.5em",
              fontWeight: 600
            }}>Combo Signatures</h3>
            <table style={{
              width: "100%",
              borderCollapse: "separate",
              borderSpacing: 0,
              minWidth: "1000px"
            }}>
              <thead>
                <tr>
                  {['No.', 'Sig Name', 'Combo', 'Combo Explain', 'Sig Explain', 'Combo Result', 'R Value'].map((header, idx) => (
                    <th key={idx} style={{
                      padding: "12px 16px",
                      textAlign: "left",
                      backgroundColor: "#f8fafc",
                      color: "#4a5568",
                      fontWeight: 500,
                      borderBottom: "1px solid #e2e8f0",
                      position: "sticky",
                      top: 0,
                      zIndex: 10
                    }}>{header}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {combos.map((combo, index) => (
                  <tr key={index}>
                    <td style={{
                      padding: "12px 16px",
                      borderBottom: "1px solid #e2e8f0",
                      color: "#4a5568"
                    }}>{combo.no}</td>
                    <td style={{
                      padding: "12px 16px",
                      borderBottom: "1px solid #e2e8f0",
                      color: "#2d3748",
                      fontWeight: 500
                    }}>{combo.sig_name}</td>
                    <td style={{
                      padding: "12px 16px",
                      borderBottom: "1px solid #e2e8f0",
                      fontFamily: "monospace",
                      color: "#4a6cf7"
                    }}>{combo.combo.join(", ")}</td>
                    <td style={{
                      padding: "12px 16px",
                      borderBottom: "1px solid #e2e8f0",
                      maxWidth: "250px"
                    }}>{combo.combo_explain}</td>
                    <td style={{
                      padding: "12px 16px",
                      borderBottom: "1px solid #e2e8f0",
                      maxWidth: "250px"
                    }}>{combo.sig_explain}</td>
                    <td style={{
                      padding: "12px 16px",
                      borderBottom: "1px solid #e2e8f0",
                      color: combo.combo_reslut === 'Win' ? "#38a169" : "#e53e3e",
                      fontWeight: 600
                    }}>{combo.combo_reslut}</td>
                    <td style={{
                      padding: "12px 16px",
                      borderBottom: "1px solid #e2e8f0",
                      textAlign: "right",
                      fontFamily: "monospace"
                    }}>{combo.r_value}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </div>
    </div>
  );
}

export default GridSelector;