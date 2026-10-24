// auth.js: login and signup forms (inline errors, loading state)
document.addEventListener('DOMContentLoaded', () => {
    const loginForm  = document.getElementById('loginForm');
    const signupForm = document.getElementById('signupForm');
    const errorBox   = document.getElementById('form-error');

    function showError(msg) {
        errorBox.textContent = msg;
        errorBox.classList.toggle('show', !!msg);
    }

    function validate(form) {
        const fields = [...form.querySelectorAll('input[required]')];
        for (const f of fields) {
            if (!f.value.trim()) { f.focus(); return 'Please fill in every field.'; }
        }
        const email = form.querySelector('input[type=email]');
        if (email && !email.checkValidity()) { email.focus(); return 'Enter a valid email address.'; }
        const pw = form.querySelector('input[type=password]');
        if (form === signupForm && pw.value.length < 6) { pw.focus(); return 'Password must be at least 6 characters.'; }
        return '';
    }

    async function submit(form, btn, idleLabel, busyLabel, run) {
        showError('');
        const problem = validate(form);
        if (problem) { showError(problem); return; }
        btn.disabled = true;
        btn.textContent = busyLabel;
        try {
            await run();
        } catch (err) {
            console.error(err);
            showError('Could not reach the server. Make sure it is running and try again.');
        } finally {
            btn.disabled = false;
            btn.textContent = idleLabel;
        }
    }

    if (loginForm) {
        loginForm.addEventListener('submit', (e) => {
            e.preventDefault();
            submit(loginForm, document.getElementById('login-btn'), 'Login', 'Logging in...', async () => {
                const res = await fetch('/api/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        email: document.getElementById('email').value.trim(),
                        password: document.getElementById('password').value
                    })
                });
                const data = await res.json().catch(() => ({}));
                if (!res.ok) { showError(res.status === 401 ? 'Incorrect email or password.' : (data.error || 'Login failed.')); return; }
                data.user.token = data.token;
                localStorage.setItem('cricketUser', JSON.stringify(data.user));
                localStorage.setItem('cricketToken', data.token);
                window.location.href = 'index.html';
            });
        });
    }

    if (signupForm) {
        signupForm.addEventListener('submit', (e) => {
            e.preventDefault();
            submit(signupForm, document.getElementById('signup-btn'), 'Create Account', 'Creating account...', async () => {
                const res = await fetch('/api/register', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        fullname: document.getElementById('fullname').value.trim(),
                        email: document.getElementById('email').value.trim(),
                        password: document.getElementById('password').value
                    })
                });
                const data = await res.json().catch(() => ({}));
                if (!res.ok) { showError(data.error === 'Email exists' ? 'An account with this email already exists.' : (data.error || 'Registration failed.')); return; }
                window.location.href = 'login.html';
            });
        });
    }
});
