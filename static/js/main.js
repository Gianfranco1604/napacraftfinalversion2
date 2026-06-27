//logica del frontend de Napa Craft
//se ve la navegacion, menu movil, scroll y el formulario de contacto

//NAV efecto de sombra al hacer scroll
const navbar = document.getElementById('navbar');

window.addEventListener('scroll', () => {
  navbar.classList.toggle('scrolled', window.scrollY > 60);
  highlightActiveLink();
});

//NAV menú hamburguesa para móvil
const navToggle = document.getElementById('navToggle');
const navLinks  = document.querySelector('.nav-links');

navToggle.addEventListener('click', () => {
  navLinks.classList.toggle('open');
  navToggle.textContent = navLinks.classList.contains('open') ? '✕' : '☰';
});

//cierra el menú móvil al hacer clic en un link
document.querySelectorAll('.nav-links a').forEach(link => {
  link.addEventListener('click', () => {
    navLinks.classList.remove('open');
    navToggle.textContent = '☰';
  });
});

//NAV resalta el link de la sección visible
function highlightActiveLink() {
  const sections = document.querySelectorAll('section[id]');
  const links    = document.querySelectorAll('.nav-links a');
  let current    = '';

  sections.forEach(section => {
    const sectionTop = section.offsetTop - 120;
    if (window.scrollY >= sectionTop) {
      current = section.getAttribute('id');
    }
  });

  links.forEach(link => {
    link.classList.remove('active');
    if (link.getAttribute('href') === '#' + current) {
      link.classList.add('active');
    }
  });
}

//formulario: validacioon y envío al servidor flask
const btnEnviar = document.getElementById('btn-enviar');

btnEnviar.addEventListener('click', () => {
  const nombre  = document.getElementById('nombre').value.trim();
  const email   = document.getElementById('email').value.trim();
  const asunto  = document.getElementById('asunto').value.trim();
  const mensaje = document.getElementById('mensaje').value.trim();

//verificar que todos los campos estén llenos
  if (!nombre || !email || !asunto || !mensaje) {
    showNotification('Por favor completa todos los campos.', 'warning');
    return;
  }

//verificar que el correo tenga formato válido
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!emailRegex.test(email)) {
    showNotification('Ingresa un correo electrónico válido.', 'warning');
    return;
  }

  btnEnviar.textContent = 'Enviando...';
  btnEnviar.disabled = true;

//envío al endpoint/api/contacto del servidor Flask
  fetch('/api/contacto', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ nombre, correo: email, asunto, mensaje })
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      showNotification('¡Mensaje enviado! Te responderemos pronto.', 'success');
      btnEnviar.textContent = '✓ ¡Enviado!';
      btnEnviar.style.background = 'linear-gradient(135deg, #4caf50, #388e3c)';

//limpiar todos los campos del formulario
      ['nombre', 'email', 'asunto', 'mensaje'].forEach(id => {
        document.getElementById(id).value = '';
      });

//resetear el botón después de 4 segundos
      setTimeout(() => {
        btnEnviar.textContent = 'Enviar Mensaje';
        btnEnviar.style.background = '';
        btnEnviar.disabled = false;
      }, 4000);
    }
  })
  .catch(() => {
//por si hay un error de conexión con el servidor
    showNotification('Error al enviar el mensaje.', 'warning');
    btnEnviar.textContent = 'Enviar Mensaje';
    btnEnviar.disabled = false;
  });
});

//notificacion flotante
//muestra un mensaje temporal en la parte inferior de la pantalla
function showNotification(msg, type) {
  const prev = document.getElementById('notif');
  if (prev) prev.remove();

  const notif = document.createElement('div');
  notif.id = 'notif';
  notif.textContent = msg;
  notif.style.cssText = `
    position: fixed;
    bottom: 2rem;
    left: 50%;
    transform: translateX(-50%) translateY(20px);
    background: ${type === 'success' ? '#e8f5e9' : '#fff3e0'};
    color: ${type === 'success' ? '#2e7d32' : '#e65100'};
    border: 2px solid ${type === 'success' ? '#a5d6a7' : '#ffcc80'};
    padding: 0.9rem 2rem;
    border-radius: 50px;
    font-family: 'Nunito', sans-serif;
    font-weight: 700;
    font-size: 0.95rem;
    box-shadow: 0 8px 30px rgba(0,0,0,0.12);
    z-index: 9999;
    opacity: 0;
    transition: opacity 0.4s ease, transform 0.4s ease;
  `;

  document.body.appendChild(notif);

  requestAnimationFrame(() => {
    notif.style.opacity = '1';
    notif.style.transform = 'translateX(-50%) translateY(0)';
  });

//la notificación desaparece después de 3.5 segundos
  setTimeout(() => {
    notif.style.opacity = '0';
    notif.style.transform = 'translateX(-50%) translateY(20px)';
    setTimeout(() => notif.remove(), 400);
  }, 3500);
}
