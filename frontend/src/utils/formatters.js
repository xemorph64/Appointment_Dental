import { format, parseISO, isToday, isTomorrow, addDays } from 'date-fns';

export function formatDate(dateStr) {
  const date = typeof dateStr === 'string' ? parseISO(dateStr) : dateStr;
  if (isToday(date)) return 'Today';
  if (isTomorrow(date)) return 'Tomorrow';
  return format(date, 'EEEE, MMMM d, yyyy');
}

export function formatTime(dateStr) {
  const date = typeof dateStr === 'string' ? parseISO(dateStr) : dateStr;
  return format(date, 'h:mm a');
}

export function formatDateTime(dateStr) {
  return `${formatDate(dateStr)} at ${formatTime(dateStr)}`;
}

export function formatShortDate(dateStr) {
  const date = typeof dateStr === 'string' ? parseISO(dateStr) : dateStr;
  return format(date, 'MMM d, yyyy');
}

export function getStatusColor(status) {
  const colors = {
    pending: '#FFA726',
    confirmed: '#42A5F5',
    checked_in: '#66BB6A',
    completed: '#78909C',
    cancelled: '#EF5350',
    no_show: '#AB47BC',
  };
  return colors[status] || '#9E9E9E';
}

export function getStatusIcon(status) {
  const icons = {
    confirmed: '📋',
    checked_in: '✅',
    completed: '✔️',
    cancelled: '❌',
    no_show: '⚠️',
    pending: '🕐',
  };
  return icons[status] || '•';
}
