const now = new Date();
const today = document.querySelector('#today');
const applicationDate = today?.dateTime || localDate(now);
function localDate(d) { return [d.getFullYear(), String(d.getMonth()+1).padStart(2,'0'), String(d.getDate()).padStart(2,'0')].join('-'); }
document.querySelectorAll('[data-delete]').forEach(form => form.addEventListener('submit', event => {
  if (!window.confirm('Delete this reflection? This cannot be undone.')) event.preventDefault();
}));
const calendar = document.querySelector('#calendar');
if (calendar) {
  const entries = Array.from(document.querySelectorAll('[data-entry-date]'));
  const days = new Map();
  entries.forEach(entry => { const date = entry.dataset.entryDate; if (!days.has(date)) days.set(date, []); days.get(date).push(entry.id); });
  const [appYear, appMonth] = applicationDate.split('-').map(Number);
  let month = new Date(appYear, appMonth - 1, 1);
  if (entries.length) { const [y,m] = entries[0].dataset.entryDate.split('-').map(Number); month = new Date(y,m-1,1); }
  const grid = document.querySelector('#calendar-days');
  function renderMonth() {
    document.querySelector('#calendar-month').textContent = month.toLocaleDateString(undefined, {month:'long',year:'numeric'});
    grid.replaceChildren();
    ['S','M','T','W','T','F','S'].forEach(day => { const el = document.createElement('b'); el.textContent = day; grid.append(el); });
    for(let n=0; n<month.getDay(); n++) grid.append(document.createElement('span'));
    const count = new Date(month.getFullYear(), month.getMonth()+1,0).getDate();
    for(let day=1; day<=count; day++) {
      const date = localDate(new Date(month.getFullYear(),month.getMonth(),day));
      const ids = days.get(date);
      const el = document.createElement(ids ? 'a' : 'span');
      el.textContent = day;
      if(ids) { el.href = '#' + ids[0]; el.setAttribute('aria-label', date + ': ' + ids.length + ' reflections'); }
      if(date === applicationDate) { el.classList.add('today'); el.setAttribute('aria-current','date'); }
      grid.append(el);
    }
  }
  document.querySelector('#prev-month').addEventListener('click', () => { month.setMonth(month.getMonth()-1); renderMonth(); });
  document.querySelector('#next-month').addEventListener('click', () => { month.setMonth(month.getMonth()+1); renderMonth(); });
  renderMonth();
}

