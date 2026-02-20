import React, { useState, useEffect, useCallback } from 'react';
import { appointmentsAPI, schedulingAPI, patientsAPI, clinicAPI } from '../../api';
import { formatTime, getStatusColor, getStatusIcon } from '../../utils/formatters';
import { format, addDays, subDays } from 'date-fns';
import toast from 'react-hot-toast';
import {
  FiChevronLeft, FiChevronRight, FiPlus, FiSearch,
  FiCheck, FiX, FiAlertTriangle, FiRefreshCw
} from 'react-icons/fi';

export default function Dashboard() {
  const [currentDate, setCurrentDate] = useState(new Date());
  const [appointments, setAppointments] = useState([]);
  const [dentists, setDentists] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showBookModal, setShowBookModal] = useState(false);
  const [showPatientSearch, setShowPatientSearch] = useState(false);

  const dateStr = format(currentDate, 'yyyy-MM-dd');
  const displayDate = format(currentDate, 'EEEE, MMMM d, yyyy');
  const isToday = format(new Date(), 'yyyy-MM-dd') === dateStr;

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [apptRes, dentistRes] = await Promise.all([
        appointmentsAPI.list({ date: dateStr }),
        schedulingAPI.getDentists(),
      ]);
      const apptData = apptRes.data.results || apptRes.data;
      const dentistData = dentistRes.data.results || dentistRes.data;
      setAppointments(Array.isArray(apptData) ? apptData : []);
      setDentists(Array.isArray(dentistData) ? dentistData : []);
    } catch (err) {
      toast.error('Failed to load appointments');
    } finally {
      setLoading(false);
    }
  }, [dateStr]);

  useEffect(() => { loadData(); }, [loadData]);

  // Group appointments by dentist
  const appointmentsByDentist = dentists.reduce((acc, dentist) => {
    acc[dentist.id] = {
      dentist,
      appointments: appointments
        .filter(a => a.dentist === dentist.id)
        .sort((a, b) => new Date(a.start_time) - new Date(b.start_time)),
    };
    return acc;
  }, {});

  // Quick actions
  const handleCheckIn = async (id) => {
    try {
      await appointmentsAPI.checkIn(id);
      toast.success('Patient checked in!');
      loadData();
    } catch (err) {
      toast.error(err.response?.data?.error || 'Failed to check in');
    }
  };

  const handleComplete = async (id) => {
    try {
      await appointmentsAPI.complete(id, '');
      toast.success('Appointment completed');
      loadData();
    } catch (err) {
      toast.error(err.response?.data?.error || 'Failed to complete');
    }
  };

  const handleNoShow = async (id) => {
    if (!window.confirm('Mark this patient as no-show?')) return;
    try {
      await appointmentsAPI.noShow(id);
      toast.success('Marked as no-show');
      loadData();
    } catch (err) {
      toast.error(err.response?.data?.error || 'Failed to mark no-show');
    }
  };

  const handleCancel = async (id) => {
    const reason = window.prompt('Cancellation reason (optional):');
    if (reason === null) return;
    try {
      await appointmentsAPI.cancel(id, reason);
      toast.success('Appointment cancelled');
      loadData();
    } catch (err) {
      toast.error(err.response?.data?.error || 'Failed to cancel');
    }
  };

  // Stats
  const totalToday = appointments.filter(a => a.status !== 'cancelled').length;
  const checkedIn = appointments.filter(a => a.status === 'checked_in').length;
  const completed = appointments.filter(a => a.status === 'completed').length;
  const noShows = appointments.filter(a => a.status === 'no_show').length;

  return (
    <div className="dashboard">
      {/* Header */}
      <div className="dashboard-header">
        <div className="dashboard-date-nav">
          <button onClick={() => setCurrentDate(subDays(currentDate, 1))} className="btn btn-sm">
            <FiChevronLeft />
          </button>
          <h2>{isToday ? `Today — ${displayDate}` : displayDate}</h2>
          <button onClick={() => setCurrentDate(addDays(currentDate, 1))} className="btn btn-sm">
            <FiChevronRight />
          </button>
          {!isToday && (
            <button onClick={() => setCurrentDate(new Date())} className="btn btn-sm btn-outline">
              Today
            </button>
          )}
        </div>
        <div className="dashboard-actions">
          <button onClick={() => setShowBookModal(true)} className="btn btn-primary">
            <FiPlus /> New Appointment
          </button>
          <button onClick={loadData} className="btn btn-outline">
            <FiRefreshCw />
          </button>
        </div>
      </div>

      {/* Stats Bar */}
      <div className="stats-bar">
        <div className="stat-item">
          <span className="stat-num">{totalToday}</span>
          <span className="stat-label">Total</span>
        </div>
        <div className="stat-item" style={{ color: '#66BB6A' }}>
          <span className="stat-num">{checkedIn}</span>
          <span className="stat-label">Checked In</span>
        </div>
        <div className="stat-item" style={{ color: '#78909C' }}>
          <span className="stat-num">{completed}</span>
          <span className="stat-label">Completed</span>
        </div>
        <div className="stat-item" style={{ color: '#AB47BC' }}>
          <span className="stat-num">{noShows}</span>
          <span className="stat-label">No-Shows</span>
        </div>
      </div>

      {/* Schedule Grid */}
      {loading ? (
        <div className="loading-screen">Loading schedule...</div>
      ) : (
        <div className="schedule-grid">
          {Object.values(appointmentsByDentist).map(({ dentist, appointments: appts }) => (
            <div key={dentist.id} className="dentist-column">
              <div className="dentist-column-header">
                <h3>{dentist.name}</h3>
                <span className="appt-count">{appts.length} appointments</span>
              </div>

              {appts.length === 0 ? (
                <div className="empty-schedule">No appointments</div>
              ) : (
                <div className="appointment-list">
                  {appts.map((appt) => (
                    <div
                      key={appt.id}
                      className={`appointment-card status-${appt.status}`}
                      style={{ borderLeftColor: appt.appointment_type_detail?.color || '#ccc' }}
                    >
                      <div className="appt-time">
                        <span className="appt-status-icon">{getStatusIcon(appt.status)}</span>
                        {formatTime(appt.start_time)} - {formatTime(appt.end_time)}
                      </div>
                      <div className="appt-patient">
                        {appt.patient_detail?.full_name || 'Unknown Patient'}
                      </div>
                      <div className="appt-type">
                        {appt.appointment_type_detail?.name}
                      </div>
                      <div className="appt-status-badge" style={{
                        backgroundColor: getStatusColor(appt.status) + '20',
                        color: getStatusColor(appt.status),
                      }}>
                        {appt.status_display}
                      </div>

                      {/* Quick Actions */}
                      <div className="appt-actions">
                        {appt.status === 'confirmed' && (
                          <>
                            <button onClick={() => handleCheckIn(appt.id)}
                              className="action-btn check-in" title="Check In">
                              <FiCheck />
                            </button>
                            <button onClick={() => handleNoShow(appt.id)}
                              className="action-btn no-show" title="No Show">
                              <FiAlertTriangle />
                            </button>
                            <button onClick={() => handleCancel(appt.id)}
                              className="action-btn cancel" title="Cancel">
                              <FiX />
                            </button>
                          </>
                        )}
                        {appt.status === 'checked_in' && (
                          <button onClick={() => handleComplete(appt.id)}
                            className="action-btn complete" title="Complete">
                            <FiCheck />
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* New Appointment Modal */}
      {showBookModal && (
        <BookModal
          dentists={dentists}
          onClose={() => setShowBookModal(false)}
          onBooked={() => { setShowBookModal(false); loadData(); }}
        />
      )}
    </div>
  );
}

// ======================== BOOK MODAL ========================
function BookModal({ dentists, onClose, onBooked }) {
  const [patients, setPatients] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [appointmentTypes, setAppointmentTypes] = useState([]);
  const [selectedType, setSelectedType] = useState('');
  const [selectedDentist, setSelectedDentist] = useState('');
  const [selectedDate, setSelectedDate] = useState(format(new Date(), 'yyyy-MM-dd'));
  const [availableSlots, setAvailableSlots] = useState([]);
  const [selectedSlot, setSelectedSlot] = useState(null);
  const [source, setSource] = useState('phone');
  const [notes, setNotes] = useState('');
  const [loading, setLoading] = useState(false);

  // New patient form
  const [showNewPatient, setShowNewPatient] = useState(false);
  const [newPatient, setNewPatient] = useState({
    first_name: '', last_name: '', phone: '', email: '',
  });

  useEffect(() => {
    clinicAPI.getAppointmentTypes().then(res => {
      const data = res.data.results || res.data;
      setAppointmentTypes(Array.isArray(data) ? data : []);
    });
  }, []);

  // Patient search
  useEffect(() => {
    if (searchQuery.length < 2) { setPatients([]); return; }
    const timeout = setTimeout(() => {
      patientsAPI.search(searchQuery).then(res => {
        setPatients(res.data.results || res.data || []);
      });
    }, 300);
    return () => clearTimeout(timeout);
  }, [searchQuery]);

  // Load slots
  useEffect(() => {
    if (!selectedDate || !selectedType) return;
    schedulingAPI.getAvailability({
      date: selectedDate,
      type_id: selectedType,
      dentist_id: selectedDentist || undefined,
    }).then(res => {
      setAvailableSlots(res.data || []);
    });
  }, [selectedDate, selectedType, selectedDentist]);

  const handleCreatePatient = async () => {
    try {
      const res = await patientsAPI.create(newPatient);
      setSelectedPatient(res.data);
      setShowNewPatient(false);
      toast.success('Patient created!');
    } catch (err) {
      toast.error('Failed to create patient');
    }
  };

  const handleBook = async () => {
    if (!selectedPatient || !selectedSlot) {
      toast.error('Please select patient and time slot');
      return;
    }
    setLoading(true);
    try {
      await appointmentsAPI.receptionistBook({
        patient_id: selectedPatient.id,
        dentist_id: selectedSlot.dentist_id,
        appointment_type_id: parseInt(selectedType),
        start_time: selectedSlot.start_time,
        source,
        notes,
      });
      toast.success('Appointment booked!');
      onBooked();
    } catch (err) {
      toast.error(err.response?.data?.error || 'Booking failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2>New Appointment</h2>
          <button onClick={onClose} className="modal-close"><FiX /></button>
        </div>

        <div className="modal-body">
          {/* Patient Selection */}
          <div className="form-section">
            <h3>Patient</h3>
            {selectedPatient ? (
              <div className="selected-patient">
                <span>{selectedPatient.first_name} {selectedPatient.last_name} — {selectedPatient.phone}</span>
                <button onClick={() => setSelectedPatient(null)} className="btn btn-sm">Change</button>
              </div>
            ) : (
              <>
                <div className="search-input-wrapper">
                  <FiSearch />
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={e => setSearchQuery(e.target.value)}
                    placeholder="Search by name or phone..."
                    autoFocus
                  />
                </div>
                {patients.length > 0 && (
                  <div className="search-results">
                    {patients.map(p => (
                      <button key={p.id} className="search-result-item"
                        onClick={() => { setSelectedPatient(p); setSearchQuery(''); }}>
                        {p.first_name} {p.last_name} — {p.phone}
                      </button>
                    ))}
                  </div>
                )}
                <button onClick={() => setShowNewPatient(true)} className="btn btn-sm btn-outline">
                  <FiPlus /> New Patient
                </button>
                {showNewPatient && (
                  <div className="new-patient-form">
                    <div className="form-row">
                      <input placeholder="First Name" value={newPatient.first_name}
                        onChange={e => setNewPatient({ ...newPatient, first_name: e.target.value })} />
                      <input placeholder="Last Name" value={newPatient.last_name}
                        onChange={e => setNewPatient({ ...newPatient, last_name: e.target.value })} />
                    </div>
                    <input placeholder="Phone" value={newPatient.phone}
                      onChange={e => setNewPatient({ ...newPatient, phone: e.target.value })} />
                    <input placeholder="Email" value={newPatient.email}
                      onChange={e => setNewPatient({ ...newPatient, email: e.target.value })} />
                    <button onClick={handleCreatePatient} className="btn btn-primary btn-sm">
                      Create Patient
                    </button>
                  </div>
                )}
              </>
            )}
          </div>

          {/* Appointment Details */}
          <div className="form-section">
            <h3>Appointment</h3>
            <div className="form-row">
              <div className="form-group">
                <label>Type</label>
                <select value={selectedType} onChange={e => setSelectedType(e.target.value)}>
                  <option value="">Select...</option>
                  {appointmentTypes.map(t => (
                    <option key={t.id} value={t.id}>{t.name} ({t.duration_minutes}min)</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Source</label>
                <select value={source} onChange={e => setSource(e.target.value)}>
                  <option value="phone">Phone</option>
                  <option value="walk_in">Walk-in</option>
                  <option value="online_receptionist">Online</option>
                </select>
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Date</label>
                <input type="date" value={selectedDate}
                  onChange={e => setSelectedDate(e.target.value)} />
              </div>
              <div className="form-group">
                <label>Dentist (Optional)</label>
                <select value={selectedDentist} onChange={e => setSelectedDentist(e.target.value)}>
                  <option value="">Any</option>
                  {dentists.map(d => (
                    <option key={d.id} value={d.id}>{d.name}</option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {/* Slots */}
          {availableSlots.length > 0 && (
            <div className="form-section">
              <h3>Available Time Slots</h3>
              <div className="time-slots-grid compact">
                {availableSlots.map((slot, idx) => (
                  <button
                    key={idx}
                    className={`time-slot ${selectedSlot === slot ? 'selected' : ''}`}
                    onClick={() => setSelectedSlot(slot)}
                  >
                    {formatTime(slot.start_time)}
                    <small>{slot.dentist_name}</small>
                  </button>
                ))}
              </div>
            </div>
          )}

          <div className="form-group">
            <label>Notes</label>
            <textarea value={notes} onChange={e => setNotes(e.target.value)}
              placeholder="Optional notes..." rows={2} />
          </div>
        </div>

        <div className="modal-footer">
          <button onClick={onClose} className="btn btn-outline">Cancel</button>
          <button onClick={handleBook} className="btn btn-primary" disabled={loading || !selectedPatient || !selectedSlot}>
            {loading ? 'Booking...' : 'Book Appointment'}
          </button>
        </div>
      </div>
    </div>
  );
}

// clinicAPI already imported at top
