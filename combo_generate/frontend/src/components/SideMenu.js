import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { FaHome, FaSearch, FaDice, FaSignOutAlt, FaEdit, FaThLarge } from 'react-icons/fa';
import '../styles/SideMenu.css';

const SideMenu = ({ onLogout, closeMenu }) => {
  const location = useLocation();
  const navigate = useNavigate();
  
  const handleLogout = (e) => {
    e.stopPropagation();
    onLogout();
    navigate('/login');
    closeMenu();
  };
  
  const handleItemClick = (e) => {
    e.stopPropagation();
    closeMenu();
  };
  
  const menuItems = [
    { 
      path: '/', 
      icon: <FaHome className="menu-icon" />, 
      label: 'Home' 
    },
    { 
      path: '/combo-generate', 
      icon: <FaDice className="menu-icon" />, 
      label: 'Combo Generate' 
    },
    { 
      path: '/combo-search', 
      icon: <FaSearch className="menu-icon" />, 
      label: 'Combo Search' 
    },
    { 
      path: '/n3-search', 
      icon: <FaSearch className="menu-icon" />, 
      label: 'N3 Search' 
    },
    { 
      path: '/pattern-search', 
      icon: <FaThLarge className="menu-icon" />, 
      label: 'Pattern Search' 
    },
    { 
      path: '/combo-update', 
      icon: <FaEdit className="menu-icon" />, 
      label: 'Combo Update' 
    },
  ];

  return (
    <div className="side-menu" onClick={handleItemClick}>
      <div className="menu-header">
        <h2>Menu</h2>
      </div>
      <nav>
        <ul>
          {menuItems.map((item) => (
            <li 
              key={item.path} 
              className={location.pathname === item.path ? 'active' : ''}
            >
              <Link to={item.path} onClick={handleItemClick}>
                {item.icon}
                <span>{item.label}</span>
              </Link>
            </li>
          ))}
          <li className="logout-item">
            <button onClick={handleLogout} className="logout-button">
              <FaSignOutAlt className="menu-icon" />
              <span>Logout</span>
            </button>
          </li>
        </ul>
      </nav>
    </div>
  );
};

export default SideMenu;
