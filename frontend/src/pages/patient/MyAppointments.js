import React, { useState, useEffect } from 'react';
import { appointmentsAPI } from '../../api';
import { formatDate, formatTime, getStatusColor, getStatusIcon } from '../../utils/formatters';
import { useAuth } from '../../contexts/AuthContext';
import { FiCalendar, FiClock, FiX, FiFilter } from 'react-icons/fi';
import toast from 'react-hot-toast';

export default function MyAppointments() {
  const { user } = useAuth();
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('upcoming'); // upcoming | past | all

  useEffect(() => {
    loadAppointments();
  }, [filter]);

  const loadAppointments = async () => {
    setLoading(true);
    try {
      const params = {};
      if (filter === 'upcoming') params.status = 'confirmed,pending,checked_in';
      if (filter === 'past') params.status = 'completed,cancelled,no_show';
      const res = await appointmentsAPI.list(params);
      const data = res.data.results || res.data;
      setAppointments(Array.isArray(data) ? data : []);
    } catch (err) {
      toast.error('Failed to load appointments');
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async (id) => {
    if (!window.confirm('Are you sure you want to cancel this appointment?')) return;
    try {
      await appointmentsAPI.cancel(id, 'Cancelled by patient');
      toast.success('Appointment cancelled');
      loadAppointments();
    } catch (err) {
      toast.error(err.response?.data?.error || 'Failed to cancel');
    }
  };

  const upcomingAppts = appointments.filter(
    a => ['confirmed', 'pending', 'checked_in'].includes(a.status)
  );
  const pastAppts = appointments.filter(
    a => ['completed', 'cancelled', 'no_show'].includes(a.status)
  );
  const displayAppts = filter === 'upcoming' ? upcomingAppts
    : filter === 'past' ? pastAppts : appointments;

  return (
    <div className="my-appointments-page">
      <div className="page-header">
        <h1><FiCalendar /> My Appointments</h1>
        <div className="filter-tabs">
          <button className={`tab ${filter === 'upcoming' ? 'active' : ''}`}
            onClick={() => setFilter('upcoming')}>
            Upcoming
          </button>
          <button className={`tab ${filter === 'past' ? 'active' : ''}`}
            onClick={() => setFilter('past')}>
            Past
          </button>
          <button className={`tab ${filter === 'all' ? 'active' : ''}`}
            onClick={() => setFilter('all')}>
            All
          </button>
        </div>
      </div>

      {loading ? (
        <div className="loading-screen">Loading appointments...</div>
      ) : displayAppts.length === 0 ? (
        <div className="empty-state">
          <FiCalendar size={48} />
          <h2>No {filter} appointments</h2>
          <p>{filter === 'upcoming'
            ? 'You have no upcoming appointments. Book one now!'
            : 'No appointments found for this filter.'}</p>
          {filter === 'upcoming' && (
            <a href="/book" className="btn btn-primary">Book Appointment</a>
          )}
        </div>
      ) : (
        <div className="appointments-list">
          {displayAppts.map(appt => (
            <div key={appt.id} className={`appointment-detail-card status-${appt.status}`}>
              <div className="appt-detail-left"
                style={{ borderLeftColor: appt.appointment_type_detail?.color || '#4FC3F7' }}>
                <div className="appt-detail-date">
                  <FiCalendar />
                  {formatDate(appt.start_time)}
                </div>
                <div className="appt-detail-time">
                  <FiClock />
                  {formatTime(appt.start_time)} — {formatTime(appt.end_time)}
                </div>
              </div>
              <div className="appt-detail-center">
                <h3>{appt.appointment_type_detail?.name || 'Appointment'}</h3>
                <p className="appt-dentist">
                  Dr. {appt.dentist_detail?.name || 'TBD'}
                </p>
                {appt.notes && (
                  <p className="appt-notes">{appt.notes}</p>
                )}
              </div>
              <div className="appt-detail-right">
                <span className="status-badge" style={{
                  backgroundColor: getStatusColor(appt.status) + '20',
                  color: getStatusColor(appt.status),
                }}>
                  {getStatusIcon(appt.status)} {appt.status_display}
                </span>
                {(appt.status === 'confirmed' || appt.status === 'pending') && (
                  <button onClick={() => handleCancel(appt.id)}
                    className="btn btn-sm btn-danger">
                    <FiX /> Cancel
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
