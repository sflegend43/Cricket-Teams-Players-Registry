// signup.js: signup form (inline validation, loading state, show/hide password).
// Backend call and redirect are the same as before: POST /api/register, then go to login.html.
document.addEventListener('DOMContentLoaded', () => {
    const form      = document.getElementById('signupForm');
    const errorBox  = document.getElementById('form-error');
    const submitBtn = document.getElementById('signup-btn');
    const btnLabel  = submitBtn.querySelector('.lg-btn-tx');

    const fields = {
        fullname: { input: document.getElementById('fullname'), box: document.getElementById('field-fullname'), err: document.getElementById('fullname-err') },
        email:    { input: document.getElementById('email'),    box: document.getElementById('field-email'),    err: document.getElementById('email-err') },
        password: { input: document.getElementById('password'), box: document.getElementById('field-password'), err: document.getElementById('password-err') },
        confirm:  { input: document.getElementById('confirm'),  box: document.getElementById('field-confirm'),  err: document.getElementById('confirm-err') }
    };

    function showError(msg) {
        errorBox.textContent = msg;
        errorBox.classList.toggle('show', !!msg);
    }

    function setFieldError(f, msg) {
        f.box.classList.toggle('is-bad', !!msg);
        f.input.setAttribute('aria-invalid', msg ? 'true' : 'false');
        f.err.textContent = msg;
        f.err.hidden = !msg;
    }

    const check = {
        fullname() {
            return fields.fullname.input.value.trim() ? '' : 'Enter your full name.';
        },
        email() {
            const input = fields.email.input;
            if (!input.value.trim()) return 'Enter your email address.';
            return input.checkValidity() ? '' : 'Enter a valid email address, like you@example.com.';
        },
        password() {
            const v = fields.password.input.value;
            if (!v) return 'Enter a password.';
            return v.length >= 6 ? '' : 'Password must be at least 6 characters.';
        },
        confirm() {
            const v = fields.confirm.input.value;
            if (!v) return 'Confirm your password.';
            return v === fields.password.input.value ? '' : 'Passwords do not match.';
        }
    };

    // Re-check a field as the user fixes it, once it has been flagged.
    Object.keys(fields).forEach((name) => {
        fields[name].input.addEventListener('input', () => {
            if (fields[name].box.classList.contains('is-bad')) setFieldError(fields[name], check[name]());
            if (name === 'password' && fields.confirm.box.classList.contains('is-bad')) {
                setFieldError(fields.confirm, check.confirm());
            }
        });
    });
    fields.email.input.addEventListener('blur', () => {
        if (fields.email.input.value) setFieldError(fields.email, check.email());
    });

    // Show / hide password, one toggle per field.
    document.querySelectorAll('[data-toggle-password]').forEach((btn) => {
        const input = document.getElementById(btn.dataset.togglePassword);
        const eyeOn = btn.querySelector('.lg-eye-on');
        const eyeOff = btn.querySelector('.lg-eye-off');
        btn.addEventListener('click', () => {
            const reveal = input.type === 'password';
            input.type = reveal ? 'text' : 'password';
            eyeOn.hidden = reveal;
            eyeOff.hidden = !reveal;
            btn.setAttribute('aria-pressed', String(reveal));
            btn.setAttribute('aria-label', reveal ? 'Hide password' : 'Show password');
            input.focus();
        });
    });

    function setBusy(busy) {
        submitBtn.disabled = busy;
        submitBtn.classList.toggle('is-busy', busy);
        submitBtn.setAttribute('aria-busy', String(busy));
        btnLabel.textContent = busy ? 'Creating account...' : 'Create Account';
    }

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        showError('');

        let firstBad = null;
        Object.keys(fields).forEach((name) => {
            const problem = check[name]();
            setFieldError(fields[name], problem);
            if (problem && !firstBad) firstBad = fields[name].input;
        });
        if (firstBad) { firstBad.focus(); return; }

        setBusy(true);
        try {
            const res = await fetch('/api/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    fullname: fields.fullname.input.value.trim(),
                    email: fields.email.input.value.trim(),
                    password: fields.password.input.value
                })
            });
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                showError(data.error === 'Email exists' ? 'An account with this email already exists.' : (data.error || 'Registration failed.'));
                return;
            }
            window.location.href = 'login.html';
        } catch (err) {
            console.error(err);
            showError('Could not reach the server. Make sure it is running and try again.');
        } finally {
            setBusy(false);
        }
    });
});
