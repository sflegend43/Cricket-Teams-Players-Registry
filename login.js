// login.js: login form (inline validation, loading state, show/hide password, remember me).
// The backend call and session handling are the same as before: POST /api/login, then store
// the user (with token) in localStorage under 'cricketUser' and go to index.html.
document.addEventListener('DOMContentLoaded', () => {
    const REMEMBER_KEY = 'cricketRememberEmail';

    const form        = document.getElementById('loginForm');
    const emailInput  = document.getElementById('email');
    const passInput   = document.getElementById('password');
    const emailField  = document.getElementById('field-email');
    const passField   = document.getElementById('field-password');
    const emailErr    = document.getElementById('email-err');
    const passErr     = document.getElementById('password-err');
    const errorBox    = document.getElementById('form-error');
    const loginBtn    = document.getElementById('login-btn');
    const btnLabel    = loginBtn.querySelector('.lg-btn-tx');
    const remember    = document.getElementById('remember');
    const forgotBtn   = document.getElementById('forgot-btn');
    const eyeBtn      = document.getElementById('toggle-password');
    const eyeOn       = eyeBtn.querySelector('.lg-eye-on');
    const eyeOff      = eyeBtn.querySelector('.lg-eye-off');

    // ---------- messages ----------
    function showMessage(msg, kind) {
        errorBox.textContent = msg;
        errorBox.classList.toggle('show', !!msg);
        errorBox.classList.toggle('is-info', kind === 'info');
    }

    function setFieldError(field, input, errEl, msg) {
        field.classList.toggle('is-bad', !!msg);
        input.setAttribute('aria-invalid', msg ? 'true' : 'false');
        errEl.textContent = msg;
        errEl.hidden = !msg;
    }

    // ---------- validation ----------
    function emailProblem() {
        const v = emailInput.value.trim();
        if (!v) return 'Enter your email address.';
        if (!emailInput.checkValidity()) return 'Enter a valid email address, like you@example.com.';
        return '';
    }

    function passwordProblem() {
        return passInput.value ? '' : 'Enter your password.';
    }

    emailInput.addEventListener('blur', () => {
        if (emailInput.value) setFieldError(emailField, emailInput, emailErr, emailProblem());
    });
    emailInput.addEventListener('input', () => {
        if (emailField.classList.contains('is-bad')) setFieldError(emailField, emailInput, emailErr, emailProblem());
    });
    passInput.addEventListener('input', () => {
        if (passField.classList.contains('is-bad')) setFieldError(passField, passInput, passErr, passwordProblem());
    });

    // ---------- show / hide password ----------
    eyeBtn.addEventListener('click', () => {
        const reveal = passInput.type === 'password';
        passInput.type = reveal ? 'text' : 'password';
        eyeOn.hidden = reveal;
        eyeOff.hidden = !reveal;
        eyeBtn.setAttribute('aria-pressed', String(reveal));
        eyeBtn.setAttribute('aria-label', reveal ? 'Hide password' : 'Show password');
        passInput.focus();
    });

    // ---------- remember me ----------
    try {
        const saved = localStorage.getItem(REMEMBER_KEY);
        if (saved) { emailInput.value = saved; remember.checked = true; }
    } catch (e) { /* storage unavailable, the field just starts empty */ }

    function persistEmail() {
        try {
            if (remember.checked) localStorage.setItem(REMEMBER_KEY, emailInput.value.trim());
            else localStorage.removeItem(REMEMBER_KEY);
        } catch (e) { /* ignore */ }
    }

    // ---------- forgot password ----------
    // TODO: no reset flow exists yet. Replace this message when /api password reset is built.
    forgotBtn.addEventListener('click', () => {
        showMessage('Password reset is not available yet. Ask an administrator to reset it for you.', 'info');
    });

    // ---------- submit ----------
    function setBusy(busy) {
        loginBtn.disabled = busy;
        loginBtn.classList.toggle('is-busy', busy);
        loginBtn.setAttribute('aria-busy', String(busy));
        btnLabel.textContent = busy ? 'Logging in...' : 'Login';
    }

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        showMessage('');

        const eProblem = emailProblem();
        const pProblem = passwordProblem();
        setFieldError(emailField, emailInput, emailErr, eProblem);
        setFieldError(passField, passInput, passErr, pProblem);
        if (eProblem) { emailInput.focus(); return; }
        if (pProblem) { passInput.focus(); return; }

        setBusy(true);
        try {
            const res = await fetch('/api/login', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    email: emailInput.value.trim(),
                    password: passInput.value
                })
            });
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                showMessage(res.status === 401 ? 'Incorrect email or password.' : (data.error || 'Login failed.'));
                return;
            }
            data.user.token = data.token;
            localStorage.setItem('cricketUser', JSON.stringify(data.user));
            localStorage.setItem('cricketToken', data.token);
            persistEmail();
            window.location.href = 'index.html';
        } catch (err) {
            console.error(err);
            showMessage('Could not reach the server. Make sure it is running and try again.');
        } finally {
            setBusy(false);
        }
    });
});
