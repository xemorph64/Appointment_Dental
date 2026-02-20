import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { clinicAPI } from '../../api';
import { FiCalendar, FiClock, FiPhone, FiMapPin, FiCheck } from 'react-icons/fi';

export default function LandingPage() {
  const [clinic, setClinic] = useState(null);

  useEffect(() => {
    clinicAPI.getInfo().then(res => setClinic(res.data)).catch(() => {});
  }, []);

  return (
    <div className="landing-page">
      {/* Hero Section */}
      <section className="hero">
        <div className="hero-content">
          <h1>Your Smile, Our Priority</h1>
          <p className="hero-subtitle">
            Book your dental appointment online in under a minute.
            No waiting, no phone calls — just easy scheduling.
          </p>
          <div className="hero-actions">
            <Link to="/book" className="btn btn-primary btn-lg">
              <FiCalendar /> Book Appointment
            </Link>
            <a href="tel:+15551234567" className="btn btn-outline btn-lg">
              <FiPhone /> Call Us
            </a>
          </div>
        </div>
      </section>

      {/* Why Book Online */}
      <section className="features-section">
        <h2>Why Book Online?</h2>
        <div className="features-grid">
          <div className="feature-card">
            <div className="feature-icon"><FiClock /></div>
            <h3>24/7 Booking</h3>
            <p>Book anytime, day or night. See real-time availability instantly.</p>
          </div>
          <div className="feature-card">
            <div className="feature-icon"><FiCalendar /></div>
            <h3>No Wait Times</h3>
            <p>Pick your preferred date, time, and dentist. Skip the queue.</p>
          </div>
          <div className="feature-card">
            <div className="feature-icon"><FiCheck /></div>
            <h3>Instant Confirmation</h3>
            <p>Get email confirmation and reminders. Never forget an appointment.</p>
          </div>
        </div>
      </section>

      {/* Services */}
      <section className="services-section">
        <h2>Our Services</h2>
        <div className="services-grid">
          {[
            { name: 'Checkup & Cleaning', icon: '🦷', desc: 'Regular dental exams and professional cleaning' },
            { name: 'Emergency Care', icon: '🚨', desc: 'Same-day urgent dental care for pain & emergencies' },
            { name: 'Fillings', icon: '🔧', desc: 'Tooth-colored fillings for cavities' },
            { name: 'Root Canal', icon: '⚕️', desc: 'Expert endodontic treatment' },
            { name: 'Extractions', icon: '🏥', desc: 'Safe and gentle tooth removal' },
            { name: 'Cosmetic Dentistry', icon: '✨', desc: 'Brighten and perfect your smile' },
          ].map((service) => (
            <div key={service.name} className="service-card">
              <span className="service-icon">{service.icon}</span>
              <h3>{service.name}</h3>
              <p>{service.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Clinic Info */}
      {clinic && (
        <section className="clinic-info-section">
          <h2>Visit Us</h2>
          <div className="clinic-info-card">
            <div className="clinic-info-item">
              <FiMapPin />
              <span>{clinic.address}</span>
            </div>
            <div className="clinic-info-item">
              <FiPhone />
              <span>{clinic.phone}</span>
            </div>
            <div className="clinic-info-item">
              <FiClock />
              <span>Mon—Fri: 8AM—6PM | Sat: 9AM—1PM</span>
            </div>
          </div>
        </section>
      )}

      {/* CTA */}
      <section className="cta-section">
        <h2>Ready to Schedule?</h2>
        <p>No account needed. Book your appointment in a few clicks.</p>
        <Link to="/book" className="btn btn-primary btn-lg">
          Book Now — It's Free
        </Link>
      </section>
    </div>
  );
}
