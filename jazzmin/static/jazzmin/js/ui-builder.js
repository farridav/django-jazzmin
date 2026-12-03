(function () {
    'use strict';

    // Choices go to a cookie and the page reloads, so the server renders the preview with the same code as the real settings
    const COOKIE = 'jazzmin_ui_tweaks';
    const OPEN = 'jazzy-ui-builder-open';
    const panel = document.getElementById('jazzy-ui-builder');
    const changes = window.ui_changes;

    const get = (key) => key.split('.').reduce((obj, part) => obj && obj[part], changes);

    function set(key, value) {
        const [name, sub] = key.split('.');
        if (sub) {
            changes[name][sub] = value;
        } else {
            changes[name] = value;
        }
    }

    function reload(cookie) {
        document.cookie = COOKIE + '=' + cookie + '; path=/; SameSite=Lax';
        sessionStorage.setItem(OPEN, '1');
        location.reload();
    }

    panel.querySelectorAll('[data-tweak]').forEach(function (el) {
        const key = el.dataset.tweak;

        if (el.type === 'checkbox') {
            el.checked = Boolean(get(key));
        } else if (el.tagName === 'SELECT') {
            el.value = get(key);
        } else {
            el.classList.toggle('active', el.dataset.value === (get(key) || ''));
        }

        el.addEventListener(el.tagName === 'BUTTON' ? 'click' : 'change', function () {
            if (el.type === 'checkbox') {
                set(key, el.checked);
            } else {
                set(key, (el.tagName === 'BUTTON' ? el.dataset.value : el.value) || false);
            }
            if (key === 'default_theme_mode') {
                // A mode picked from the navbar would otherwise hide the new default
                localStorage.removeItem('lte-theme');
            }
            reload(encodeURIComponent(JSON.stringify(changes)));
        });
    });

    document.getElementById('jazzy-ui-reset').addEventListener('click', function () {
        reload('; max-age=0');
    });

    if (sessionStorage.getItem(OPEN)) {
        sessionStorage.removeItem(OPEN);
        bootstrap.Offcanvas.getOrCreateInstance(panel).show();
    }

    document.getElementById('codeBox').addEventListener('show.bs.modal', function () {
        const code = JSON.stringify(changes, null, 4)
            .replace(/\btrue\b/g, 'True')
            .replace(/\bfalse\b/g, 'False')
            .replace(/\bnull\b/g, 'None');
        this.querySelector('.modal-body code').textContent = 'JAZZMIN_UI_TWEAKS = ' + code;
    });
})();
