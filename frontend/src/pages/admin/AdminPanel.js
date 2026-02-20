import React, { useState, useEffect } from 'react';
import { schedulingAPI, clinicAPI } from '../../api';
import { format } from 'date-fns';
import toast from 'react-hot-toast';
import {
  FiSettings, FiCalendar, FiUsers, FiPlus, FiEdit2,
  FiTrash2, FiSave, FiX, FiClock
} from 'react-icons/fi';

export default function AdminPanel() {
  const [activeTab, setActiveTab] = useState('dentists');

  return (
    <div className="admin-panel">
      <div className="admin-header">
        <h1><FiSettings /> Clinic Administration</h1>
      </div>
      <div className="admin-tabs">
        <button className={`tab ${activeTab === 'dentists' ? 'active' : ''}`}
          onClick={() => setActiveTab('dentists')}>
          <FiUsers /> Dentists
        </button>
        <button className={`tab ${activeTab === 'types' ? 'active' : ''}`}
          onClick={() => setActiveTab('types')}>
          <FiClock /> Appointment Types
        </button>
        <button className={`tab ${activeTab === 'holidays' ? 'active' : ''}`}
          onClick={() => setActiveTab('holidays')}>
          <FiCalendar /> Holidays
        </button>
        <button className={`tab ${activeTab === 'settings' ? 'active' : ''}`}
          onClick={() => setActiveTab('settings')}>
          <FiSettings /> Clinic Settings
        </button>
      </div>

      <div className="admin-content">
        {activeTab === 'dentists' && <DentistManager />}
        {activeTab === 'types' && <AppointmentTypeManager />}
        {activeTab === 'holidays' && <HolidayManager />}
        {activeTab === 'settings' && <ClinicSettingsManager />}
      </div>
    </div>
  );
}

// ==================== DENTIST MANAGER ====================
function DentistManager() {
  const [dentists, setDentists] = useState([]);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(null);
  const [showSchedule, setShowSchedule] = useState(null);

  useEffect(() => { loadDentists(); }, []);

  const loadDentists = async () => {
    setLoading(true);
    try {
      const res = await schedulingAPI.getDentists();
      const data = res.data.results || res.data;
      setDentists(Array.isArray(data) ? data : []);
    } catch (err) { toast.error('Failed to load dentists'); }
    finally { setLoading(false); }
  };

  if (loading) return <div className="loading-screen">Loading...</div>;

  return (
    <div className="admin-section">
      <div className="section-header">
        <h2>Dentists</h2>
      </div>
      <div className="data-table">
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>License #</th>
              <th>Specializations</th>
              <th>Active</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {dentists.map(d => (
              <tr key={d.id}>
                <td><strong>{d.name}</strong></td>
                <td>{d.license_number}</td>
                <td>{d.specializations?.join(', ') || 'General'}</td>
                <td>{d.is_active ? '✅' : '❌'}</td>
                <td>
                  <button onClick={() => setShowSchedule(d.id === showSchedule ? null : d.id)}
                    className="btn btn-sm btn-outline">
                    <FiCalendar /> Schedule
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {showSchedule && <ScheduleEditor dentistId={showSchedule} />}
    </div>
  );
}

// ==================== SCHEDULE EDITOR ====================
function ScheduleEditor({ dentistId }) {
  const [schedules, setSchedules] = useState([]);
  const [overrides, setOverrides] = useState([]);
  const [loading, setLoading] = useState(true);

  const dayNames = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

  useEffect(() => {
    Promise.all([
      schedulingAPI.getSchedules(dentistId),
      schedulingAPI.getOverrides(dentistId),
    ]).then(([schedRes, ovRes]) => {
      setSchedules(schedRes.data.results || schedRes.data || []);
      setOverrides(ovRes.data.results || ovRes.data || []);
      setLoading(false);
    });
  }, [dentistId]);

  if (loading) return <div className="loading-screen">Loading schedule...</div>;

  return (
    <div className="schedule-editor">
      <h3>Weekly Schedule</h3>
      <div className="weekly-schedule">
        {dayNames.map((day, idx) => {
          const sched = schedules.find(s => s.day_of_week === idx);
          return (
            <div key={idx} className={`day-schedule ${sched ? 'has-schedule' : ''}`}>
              <span className="day-name">{day}</span>
              {sched ? (
                <span className="day-hours">
                  {sched.start_time?.slice(0, 5)} — {sched.end_time?.slice(0, 5)}
                </span>
              ) : (
                <span className="day-off">Off</span>
              )}
            </div>
          );
        })}
      </div>

      {overrides.length > 0 && (
        <>
          <h3>Schedule Overrides</h3>
          <div className="overrides-list">
            {overrides.map(o => (
              <div key={o.id} className="override-item">
                <span>{format(new Date(o.date), 'MMM d, yyyy')}</span>
                <span>{o.is_available ? `${o.start_time?.slice(0, 5)} — ${o.end_time?.slice(0, 5)}` : 'Off'}</span>
                <span className="override-reason">{o.reason}</span>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}

// ==================== APPOINTMENT TYPE MANAGER ====================
function AppointmentTypeManager() {
  const [types, setTypes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState({
    name: '', duration_minutes: 30, buffer_minutes: 5, color: '#4FC3F7',
    requires_specialist: false, is_active: true,
  });

  useEffect(() => { loadTypes(); }, []);

  const loadTypes = async () => {
    try {
      const res = await clinicAPI.getAppointmentTypes();
      const data = res.data.results || res.data;
      setTypes(Array.isArray(data) ? data : []);
    } catch (err) { toast.error('Failed to load'); }
    finally { setLoading(false); }
  };

  const handleSave = async () => {
    try {
      if (editing) {
        await clinicAPI.updateAppointmentType(editing, form);
        toast.success('Updated!');
      } else {
        await clinicAPI.createAppointmentType(form);
        toast.success('Created!');
      }
      setEditing(null);
      setForm({ name: '', duration_minutes: 30, buffer_minutes: 5, color: '#4FC3F7', requires_specialist: false, is_active: true });
      loadTypes();
    } catch (err) { toast.error('Save failed'); }
  };

  const handleEdit = (t) => {
    setEditing(t.id);
    setForm({
      name: t.name, duration_minutes: t.duration_minutes,
      buffer_minutes: t.buffer_minutes, color: t.color,
      requires_specialist: t.requires_specialist, is_active: t.is_active,
    });
  };

  if (loading) return <div className="loading-screen">Loading...</div>;

  return (
    <div className="admin-section">
      <div className="section-header">
        <h2>Appointment Types</h2>
      </div>

      {/* Form */}
      <div className="inline-form">
        <input placeholder="Type name" value={form.name}
          onChange={e => setForm({ ...form, name: e.target.value })} />
        <input type="number" placeholder="Duration (min)" value={form.duration_minutes}
          onChange={e => setForm({ ...form, duration_minutes: parseInt(e.target.value) })} />
        <input type="number" placeholder="Buffer (min)" value={form.buffer_minutes}
          onChange={e => setForm({ ...form, buffer_minutes: parseInt(e.target.value) })} />
        <input type="color" value={form.color}
          onChange={e => setForm({ ...form, color: e.target.value })} />
        <label className="checkbox-label">
          <input type="checkbox" checked={form.requires_specialist}
            onChange={e => setForm({ ...form, requires_specialist: e.target.checked })} />
          Specialist
        </label>
        <button onClick={handleSave} className="btn btn-primary btn-sm">
          <FiSave /> {editing ? 'Update' : 'Add'}
        </button>
        {editing && (
          <button onClick={() => { setEditing(null); setForm({ name: '', duration_minutes: 30, buffer_minutes: 5, color: '#4FC3F7', requires_specialist: false, is_active: true }); }}
            className="btn btn-sm"><FiX /></button>
        )}
      </div>

      <div className="data-table">
        <table>
          <thead>
            <tr>
              <th>Color</th>
              <th>Name</th>
              <th>Duration</th>
              <th>Buffer</th>
              <th>Specialist</th>
              <th>Active</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {types.map(t => (
              <tr key={t.id}>
                <td><span className="color-dot" style={{ backgroundColor: t.color }} /></td>
                <td>{t.name}</td>
                <td>{t.duration_minutes} min</td>
                <td>{t.buffer_minutes} min</td>
                <td>{t.requires_specialist ? 'Yes' : 'No'}</td>
                <td>{t.is_active ? '✅' : '❌'}</td>
                <td>
                  <button onClick={() => handleEdit(t)} className="btn btn-sm">
                    <FiEdit2 />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// ==================== HOLIDAY MANAGER ====================
function HolidayManager() {
  const [holidays, setHolidays] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({ name: '', date: '', recurring_yearly: false });

  useEffect(() => { loadHolidays(); }, []);

  const loadHolidays = async () => {
    try {
      const res = await clinicAPI.getHolidays();
      const data = res.data.results || res.data;
      setHolidays(Array.isArray(data) ? data : []);
    } catch (err) { toast.error('Failed to load'); }
    finally { setLoading(false); }
  };

  const handleAdd = async () => {
    try {
      await clinicAPI.createHoliday(form);
      toast.success('Holiday added!');
      setForm({ name: '', date: '', recurring_yearly: false });
      loadHolidays();
    } catch (err) { toast.error('Failed to add holiday'); }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this holiday?')) return;
    try {
      await clinicAPI.deleteHoliday(id);
      toast.success('Deleted');
      loadHolidays();
    } catch (err) { toast.error('Failed to delete'); }
  };

  if (loading) return <div className="loading-screen">Loading...</div>;

  return (
    <div className="admin-section">
      <div className="section-header">
        <h2>Holidays</h2>
      </div>

      <div className="inline-form">
        <input placeholder="Holiday name" value={form.name}
          onChange={e => setForm({ ...form, name: e.target.value })} />
        <input type="date" value={form.date}
          onChange={e => setForm({ ...form, date: e.target.value })} />
        <label className="checkbox-label">
          <input type="checkbox" checked={form.recurring_yearly}
            onChange={e => setForm({ ...form, recurring_yearly: e.target.checked })} />
          Yearly
        </label>
        <button onClick={handleAdd} className="btn btn-primary btn-sm">
          <FiPlus /> Add
        </button>
      </div>

      <div className="data-table">
        <table>
          <thead>
            <tr><th>Name</th><th>Date</th><th>Recurring</th><th>Actions</th></tr>
          </thead>
          <tbody>
            {holidays.map(h => (
              <tr key={h.id}>
                <td>{h.name}</td>
                <td>{format(new Date(h.date + 'T00:00'), 'MMM d, yyyy')}</td>
                <td>{h.recurring_yearly ? 'Yearly' : 'One-time'}</td>
                <td>
                  <button onClick={() => handleDelete(h.id)} className="btn btn-sm btn-danger">
                    <FiTrash2 />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

// ==================== CLINIC SETTINGS ====================
function ClinicSettingsManager() {
  const [settings, setSettings] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    clinicAPI.getSettings().then(res => {
      setSettings(res.data);
      setLoading(false);
    }).catch(() => {
      toast.error('Failed to load settings');
      setLoading(false);
    });
  }, []);

  const handleSave = async () => {
    setSaving(true);
    try {
      await clinicAPI.updateSettings(settings);
      toast.success('Settings saved!');
    } catch (err) { toast.error('Save failed'); }
    finally { setSaving(false); }
  };

  if (loading || !settings) return <div className="loading-screen">Loading...</div>;

  return (
    <div className="admin-section">
      <div className="section-header">
        <h2>Clinic Settings</h2>
      </div>

      <div className="settings-form">
        <div className="form-group">
          <label>Clinic Name</label>
          <input value={settings.clinic_name || ''}
            onChange={e => setSettings({ ...settings, clinic_name: e.target.value })} />
        </div>
        <div className="form-group">
          <label>Phone</label>
          <input value={settings.clinic_phone || ''}
            onChange={e => setSettings({ ...settings, clinic_phone: e.target.value })} />
        </div>
        <div className="form-group">
          <label>Email</label>
          <input value={settings.clinic_email || ''}
            onChange={e => setSettings({ ...settings, clinic_email: e.target.value })} />
        </div>
        <div className="form-group">
          <label>Address</label>
          <textarea value={settings.clinic_address || ''}
            onChange={e => setSettings({ ...settings, clinic_address: e.target.value })} rows={2} />
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Slot Duration (min)</label>
            <input type="number" value={settings.slot_duration_minutes || 15}
              onChange={e => setSettings({ ...settings, slot_duration_minutes: parseInt(e.target.value) })} />
          </div>
          <div className="form-group">
            <label>Max Advance Booking (days)</label>
            <input type="number" value={settings.max_advance_booking_days || 30}
              onChange={e => setSettings({ ...settings, max_advance_booking_days: parseInt(e.target.value) })} />
          </div>
        </div>
        <div className="form-row">
          <div className="form-group">
            <label>Min Advance Booking (hours)</label>
            <input type="number" value={settings.min_advance_booking_hours || 2}
              onChange={e => setSettings({ ...settings, min_advance_booking_hours: parseInt(e.target.value) })} />
          </div>
          <div className="form-group">
            <label>Cancellation Window (hours)</label>
            <input type="number" value={settings.cancellation_window_hours || 24}
              onChange={e => setSettings({ ...settings, cancellation_window_hours: parseInt(e.target.value) })} />
          </div>
        </div>

        <button onClick={handleSave} className="btn btn-primary" disabled={saving}>
          <FiSave /> {saving ? 'Saving...' : 'Save Settings'}
        </button>
      </div>
    </div>
  );
}
