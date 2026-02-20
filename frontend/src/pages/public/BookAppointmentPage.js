import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { clinicAPI, schedulingAPI, appointmentsAPI } from '../../api';
import { useAuth } from '../../contexts/AuthContext';
import { formatDate, formatTime } from '../../utils/formatters';
import { format, addDays, startOfMonth, endOfMonth, eachDayOfInterval, isSameDay, parseISO, isToday } from 'date-fns';
import toast from 'react-hot-toast';
import { FiArrowLeft, FiArrowRight, FiCheck, FiClock, FiUser } from 'react-icons/fi';

const STEPS = ['Service', 'Date & Time', 'Your Info', 'Confirm'];

export default function BookAppointmentPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [loading, setLoading] = useState(false);

  // Data
  const [appointmentTypes, setAppointmentTypes] = useState([]);
  const [dentists, setDentists] = useState([]);

  // Selections
  const [selectedType, setSelectedType] = useState(null);
  const [selectedDentist, setSelectedDentist] = useState(null);
  const [currentMonth, setCurrentMonth] = useState(new Date());
  const [availableDates, setAvailableDates] = useState([]);
  const [selectedDate, setSelectedDate] = useState(null);
  const [availableSlots, setAvailableSlots] = useState([]);
  const [selectedSlot, setSelectedSlot] = useState(null);

  // Guest info
  const [guestInfo, setGuestInfo] = useState({
    first_name: user?.first_name || '',
    last_name: user?.last_name || '',
    email: user?.email || '',
    phone: user?.phone || '',
  });
  const [notes, setNotes] = useState('');

  // Booking result
  const [bookingResult, setBookingResult] = useState(null);

  // Load appointment types and dentists on mount
  useEffect(() => {
    clinicAPI.getAppointmentTypes().then(res => {
      const data = res.data.results || res.data;
      setAppointmentTypes(Array.isArray(data) ? data : []);
    });
    schedulingAPI.getDentists().then(res => {
      const data = res.data.results || res.data;
      setDentists(Array.isArray(data) ? data : []);
    });
  }, []);

  // Load available dates when type/dentist/month changes
  useEffect(() => {
    if (!selectedType) return;
    const start = format(startOfMonth(currentMonth), 'yyyy-MM-dd');
    const end = format(endOfMonth(currentMonth), 'yyyy-MM-dd');
    schedulingAPI.getAvailableDates({
      start, end,
      type_id: selectedType.id,
      dentist_id: selectedDentist?.id || undefined,
    }).then(res => {
      setAvailableDates(res.data.available_dates || []);
    });
  }, [selectedType, selectedDentist, currentMonth]);

  // Load slots when date is selected
  useEffect(() => {
    if (!selectedDate || !selectedType) return;
    setAvailableSlots([]);
    setSelectedSlot(null);
    schedulingAPI.getAvailability({
      date: format(selectedDate, 'yyyy-MM-dd'),
      type_id: selectedType.id,
      dentist_id: selectedDentist?.id || undefined,
    }).then(res => {
      setAvailableSlots(res.data || []);
    });
  }, [selectedDate, selectedType, selectedDentist]);

  const handleBook = async () => {
    setLoading(true);
    try {
      const bookingData = {
        first_name: guestInfo.first_name,
        last_name: guestInfo.last_name,
        email: guestInfo.email,
        phone: guestInfo.phone,
        dentist_id: selectedSlot.dentist_id,
        appointment_type_id: selectedType.id,
        start_time: selectedSlot.start_time,
        notes,
      };
      const res = await appointmentsAPI.guestBook(bookingData);
      setBookingResult(res.data);
      setStep(4);
      toast.success('Appointment booked successfully!');
    } catch (err) {
      toast.error(err.response?.data?.error || 'Booking failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const canProceed = () => {
    switch (step) {
      case 0: return selectedType !== null;
      case 1: return selectedSlot !== null;
      case 2: return guestInfo.first_name && guestInfo.last_name && guestInfo.email && guestInfo.phone;
      default: return true;
    }
  };

  // Calendar helpers
  const daysInMonth = eachDayOfInterval({
    start: startOfMonth(currentMonth),
    end: endOfMonth(currentMonth),
  });

  const firstDayOfWeek = startOfMonth(currentMonth).getDay();

  const isDateAvailable = (day) => {
    return availableDates.includes(format(day, 'yyyy-MM-dd'));
  };

  // Group slots by dentist
  const slotsByDentist = availableSlots.reduce((acc, slot) => {
    if (!acc[slot.dentist_name]) {
      acc[slot.dentist_name] = [];
    }
    acc[slot.dentist_name].push(slot);
    return acc;
  }, {});

  // ==================== RENDER ====================
  return (
    <div className="book-page">
      {/* Progress Bar */}
      {step < 4 && (
        <div className="booking-progress">
          {STEPS.map((s, i) => (
            <div key={s} className={`progress-step ${i === step ? 'active' : ''} ${i < step ? 'completed' : ''}`}>
              <span className="step-number">{i < step ? '✓' : i + 1}</span>
              <span className="step-label">{s}</span>
            </div>
          ))}
        </div>
      )}

      {/* Step 1: Select Service */}
      {step === 0 && (
        <div className="booking-step">
          <h2>What do you need?</h2>
          <p className="step-subtitle">Select the type of appointment</p>
          <div className="service-selection-grid">
            {appointmentTypes.map((type) => (
              <button
                key={type.id}
                className={`service-option ${selectedType?.id === type.id ? 'selected' : ''}`}
                onClick={() => setSelectedType(type)}
              >
                <div className="service-color" style={{ backgroundColor: type.color }}></div>
                <h3>{type.name}</h3>
                <p>{type.description}</p>
                <span className="service-duration">
                  <FiClock /> {type.duration_minutes} min
                </span>
              </button>
            ))}
          </div>

          {/* Optional dentist preference */}
          {selectedType && (
            <div className="dentist-preference">
              <h3>Prefer a specific dentist? (Optional)</h3>
              <div className="dentist-options">
                <button
                  className={`dentist-option ${selectedDentist === null ? 'selected' : ''}`}
                  onClick={() => setSelectedDentist(null)}
                >
                  Any Available
                </button>
                {dentists.map((d) => (
                  <button
                    key={d.id}
                    className={`dentist-option ${selectedDentist?.id === d.id ? 'selected' : ''}`}
                    onClick={() => setSelectedDentist(d)}
                  >
                    {d.name}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Step 2: Select Date & Time */}
      {step === 1 && (
        <div className="booking-step">
          <h2>Pick a Date & Time</h2>

          {/* Calendar */}
          <div className="calendar-container">
            <div className="calendar-header">
              <button onClick={() => setCurrentMonth(addDays(startOfMonth(currentMonth), -1))} className="btn btn-sm">
                <FiArrowLeft />
              </button>
              <h3>{format(currentMonth, 'MMMM yyyy')}</h3>
              <button onClick={() => setCurrentMonth(addDays(endOfMonth(currentMonth), 1))} className="btn btn-sm">
                <FiArrowRight />
              </button>
            </div>

            <div className="calendar-weekdays">
              {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(d => (
                <div key={d} className="weekday">{d}</div>
              ))}
            </div>

            <div className="calendar-days">
              {Array(firstDayOfWeek).fill(null).map((_, i) => (
                <div key={`empty-${i}`} className="calendar-day empty"></div>
              ))}
              {daysInMonth.map((day) => {
                const available = isDateAvailable(day);
                const isSelected = selectedDate && isSameDay(day, selectedDate);
                const isPast = day < new Date() && !isToday(day);
                return (
                  <button
                    key={day.toISOString()}
                    className={`calendar-day ${available ? 'available' : 'unavailable'} ${isSelected ? 'selected' : ''} ${isPast ? 'past' : ''}`}
                    onClick={() => available && setSelectedDate(day)}
                    disabled={!available || isPast}
                  >
                    {format(day, 'd')}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Time Slots */}
          {selectedDate && (
            <div className="time-slots-section">
              <h3>Available Times — {formatDate(selectedDate)}</h3>
              {Object.keys(slotsByDentist).length === 0 ? (
                <p className="no-slots">No available slots for this date.</p>
              ) : (
                Object.entries(slotsByDentist).map(([dentistName, slots]) => (
                  <div key={dentistName} className="dentist-slots-group">
                    <h4><FiUser /> {dentistName}</h4>
                    <div className="time-slots-grid">
                      {slots.map((slot, idx) => (
                        <button
                          key={idx}
                          className={`time-slot ${selectedSlot === slot ? 'selected' : ''}`}
                          onClick={() => setSelectedSlot(slot)}
                        >
                          {formatTime(slot.start_time)}
                        </button>
                      ))}
                    </div>
                  </div>
                ))
              )}
            </div>
          )}
        </div>
      )}

      {/* Step 3: Your Information */}
      {step === 2 && (
        <div className="booking-step">
          <h2>Your Information</h2>
          <p className="step-subtitle">
            {user ? 'Confirm your details' : 'No account needed — just fill in your info'}
          </p>
          <div className="guest-form">
            <div className="form-row">
              <div className="form-group">
                <label>First Name *</label>
                <input
                  type="text"
                  value={guestInfo.first_name}
                  onChange={(e) => setGuestInfo({ ...guestInfo, first_name: e.target.value })}
                  required
                />
              </div>
              <div className="form-group">
                <label>Last Name *</label>
                <input
                  type="text"
                  value={guestInfo.last_name}
                  onChange={(e) => setGuestInfo({ ...guestInfo, last_name: e.target.value })}
                  required
                />
              </div>
            </div>
            <div className="form-group">
              <label>Email *</label>
              <input
                type="email"
                value={guestInfo.email}
                onChange={(e) => setGuestInfo({ ...guestInfo, email: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label>Phone *</label>
              <input
                type="tel"
                value={guestInfo.phone}
                onChange={(e) => setGuestInfo({ ...guestInfo, phone: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label>Notes (optional)</label>
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Any special concerns or requests..."
                rows={3}
              />
            </div>
          </div>
        </div>
      )}

      {/* Step 4: Confirmation */}
      {step === 3 && (
        <div className="booking-step">
          <h2>Confirm Your Appointment</h2>
          <div className="confirmation-card">
            <div className="confirm-item">
              <span className="confirm-label">Service</span>
              <span className="confirm-value">{selectedType.name}</span>
            </div>
            <div className="confirm-item">
              <span className="confirm-label">Date</span>
              <span className="confirm-value">{formatDate(selectedDate)}</span>
            </div>
            <div className="confirm-item">
              <span className="confirm-label">Time</span>
              <span className="confirm-value">{formatTime(selectedSlot.start_time)}</span>
            </div>
            <div className="confirm-item">
              <span className="confirm-label">Dentist</span>
              <span className="confirm-value">{selectedSlot.dentist_name}</span>
            </div>
            <div className="confirm-item">
              <span className="confirm-label">Duration</span>
              <span className="confirm-value">{selectedType.duration_minutes} minutes</span>
            </div>
            <div className="confirm-item">
              <span className="confirm-label">Patient</span>
              <span className="confirm-value">{guestInfo.first_name} {guestInfo.last_name}</span>
            </div>
            <div className="confirm-item">
              <span className="confirm-label">Email</span>
              <span className="confirm-value">{guestInfo.email}</span>
            </div>
            <div className="confirm-item">
              <span className="confirm-label">Phone</span>
              <span className="confirm-value">{guestInfo.phone}</span>
            </div>
            {notes && (
              <div className="confirm-item">
                <span className="confirm-label">Notes</span>
                <span className="confirm-value">{notes}</span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Step 5: Success */}
      {step === 4 && bookingResult && (
        <div className="booking-step success-step">
          <div className="success-icon">✅</div>
          <h2>Appointment Confirmed!</h2>
          <div className="confirmation-card">
            <div className="confirm-item">
              <span className="confirm-label">Service</span>
              <span className="confirm-value">{bookingResult.appointment_type_detail?.name}</span>
            </div>
            <div className="confirm-item">
              <span className="confirm-label">Date & Time</span>
              <span className="confirm-value">
                {formatDate(bookingResult.start_time)} at {formatTime(bookingResult.start_time)}
              </span>
            </div>
            <div className="confirm-item">
              <span className="confirm-label">Dentist</span>
              <span className="confirm-value">{bookingResult.dentist_detail?.name}</span>
            </div>
          </div>
          <p className="success-note">
            A confirmation email has been sent. You'll also receive a reminder 48 hours before your appointment.
          </p>
          <div className="success-actions">
            <button onClick={() => navigate('/')} className="btn btn-primary">
              Back to Home
            </button>
            <button onClick={() => { setStep(0); setBookingResult(null); setSelectedType(null); setSelectedSlot(null); setSelectedDate(null); }}
              className="btn btn-outline">
              Book Another
            </button>
          </div>
        </div>
      )}

      {/* Navigation Buttons */}
      {step < 4 && (
        <div className="booking-nav">
          {step > 0 && (
            <button onClick={() => setStep(step - 1)} className="btn btn-outline">
              <FiArrowLeft /> Back
            </button>
          )}
          <div className="booking-nav-spacer"></div>
          {step < 3 && (
            <button
              onClick={() => setStep(step + 1)}
              className="btn btn-primary"
              disabled={!canProceed()}
            >
              Next <FiArrowRight />
            </button>
          )}
          {step === 3 && (
            <button onClick={handleBook} className="btn btn-primary btn-lg" disabled={loading}>
              <FiCheck /> {loading ? 'Booking...' : 'Confirm Booking'}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
