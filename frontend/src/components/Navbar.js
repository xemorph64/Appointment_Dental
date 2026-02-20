import React from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { FiCalendar, FiUser, FiLogOut, FiSettings, FiMenu, FiX } from 'react-icons/fi';

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [menuOpen, setMenuOpen] = React.useState(false);

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const isActive = (path) => location.pathname === path;

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <Link to="/" className="navbar-brand">
          🦷 SmileCare Dental
        </Link>

        <button className="navbar-toggle" onClick={() => setMenuOpen(!menuOpen)}>
          {menuOpen ? <FiX size={24} /> : <FiMenu size={24} />}
        </button>

        <div className={`navbar-links ${menuOpen ? 'open' : ''}`}>
          <Link to="/book" className={`nav-link ${isActive('/book') ? 'active' : ''}`}
            onClick={() => setMenuOpen(false)}>
            <FiCalendar /> Book Appointment
          </Link>

          {user ? (
            <>
              {(user.role === 'receptionist' || user.role === 'admin') && (
                <Link to="/dashboard" className={`nav-link ${isActive('/dashboard') ? 'active' : ''}`}
                  onClick={() => setMenuOpen(false)}>
                  Dashboard
                </Link>
              )}
              {user.role === 'admin' && (
                <Link to="/admin" className={`nav-link ${isActive('/admin') ? 'active' : ''}`}
                  onClick={() => setMenuOpen(false)}>
                  <FiSettings /> Admin
                </Link>
              )}
              {user.role === 'patient' && (
                <Link to="/my-appointments" className={`nav-link ${isActive('/my-appointments') ? 'active' : ''}`}
                  onClick={() => setMenuOpen(false)}>
                  My Appointments
                </Link>
              )}
              <div className="nav-user">
                <span className="nav-username">
                  <FiUser /> {user.first_name || user.username}
                  <span className="nav-role-badge">{user.role}</span>
                </span>
                <button onClick={handleLogout} className="nav-link logout-btn">
                  <FiLogOut /> Logout
                </button>
              </div>
            </>
          ) : (
            <Link to="/login" className={`nav-link ${isActive('/login') ? 'active' : ''}`}
              onClick={() => setMenuOpen(false)}>
              <FiUser /> Login
            </Link>
          )}
        </div>
      </div>
    </nav>
  );
}
