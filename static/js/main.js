
// Cursor-tracking spotlight glow on panels
document.querySelectorAll('.p5-panel').forEach(panel => {
  panel.addEventListener('mousemove', e => {
    const rect = panel.getBoundingClientRect();
    panel.style.setProperty('--mouse-x', `${e.clientX - rect.left}px`);
    panel.style.setProperty('--mouse-y', `${e.clientY - rect.top}px`);
  });
});

// Snappy scroll reveal
const observer = new IntersectionObserver((entries) => {
  entries.forEach((entry, index) => {
    if (entry.isIntersecting) {
      setTimeout(() => {
        entry.target.classList.add('is-visible');
      }, index * 60);
      observer.unobserve(entry.target);
    }
  });
}, { threshold: 0.12 });

document.querySelectorAll('.reveal').forEach(el => observer.observe(el));

// Toggle "View More" skills
const toggleSkillsBtn = document.getElementById('toggleSkillsBtn');
const toggleSkillsText = document.getElementById('toggleSkillsText');
const extraSkills = document.getElementById('extraSkills');

toggleSkillsBtn.addEventListener('click', () => {
  const isOpen = extraSkills.classList.toggle('open');
  toggleSkillsText.textContent = isOpen ? 'Show Less' : 'View More';
});

// 4. Copy Email button
const copyBtn = document.getElementById('copyEmailBtn');
const copyBtnText = document.getElementById('copyBtnText');
const emailText = document.getElementById('emailText');

copyBtn.addEventListener('click', () => {
  navigator.clipboard.writeText(emailText.textContent.trim());
  copyBtnText.textContent = 'Copied!';
  copyBtn.style.background = '#0a0a0c';
  setTimeout(() => {
    copyBtnText.textContent = 'Copy Email';
    copyBtn.style.background = '';
  }, 2000);
});

// 5. Certificate viewer (click a certificate to see its image)
const lightbox = document.getElementById('lightbox');
const lightboxImg = document.getElementById('lightboxImg');
const lightboxCaption = document.getElementById('lightboxCaption');
const lightboxClose = document.getElementById('lightboxClose');

function openCert(item) {
  const src = item.dataset.img;
  const name = item.querySelector('span').textContent.trim();
  lightboxCaption.textContent = name;
  lightboxImg.alt = name;
  lightboxImg.style.display = 'block';
  lightboxImg.onerror = () => {
    lightboxImg.style.display = 'none';
    lightboxCaption.textContent = name + ' — image not found. Add it at: ' + src;
  };
  lightboxImg.src = src;
  lightbox.classList.add('open');
  lightbox.setAttribute('aria-hidden', 'false');
}

function closeCert() {
  lightbox.classList.remove('open');
  lightbox.setAttribute('aria-hidden', 'true');
  lightboxImg.src = '';
}

document.querySelectorAll('.cert-item[data-img]').forEach(item => {
  item.addEventListener('click', () => openCert(item));
  item.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      openCert(item);
    }
  });
});

lightboxClose.addEventListener('click', closeCert);
lightbox.addEventListener('click', e => { if (e.target === lightbox) closeCert(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeCert(); });
