(function () {
    'use strict';

    // Choices go to a cookie and the page is fetched again in the background, so the preview is rendered by the same
    // code as the real settings. Its tweak classes and attributes are copied onto this page, and the rest of the page,
    // such as a half-filled form, is left alone.
    const COOKIE = 'jazzmin_ui_tweaks';
    const OPEN = 'jazzy-ui-builder-open';
    // What the navbar's colour mode buttons and theme chooser keep in localStorage
    const SAVED_IN_BROWSER = {default_theme_mode: 'lte-theme', theme: 'jazzmin-theme'};
    // These swap stylesheets, restyle every button or rearrange the change form, so the page reloads instead
    const RELOAD = ['theme', 'default_theme_mode', 'button_classes', 'actions_below_form'];
    // The elements the tweaks style, and the attributes they set. <html>'s data-bs-theme is the colour mode's.
    const TARGETS = {
        html: ['data-lte-primary', 'data-jazzmin-brand', 'data-jazzmin-radius', 'data-jazzmin-font'],
        body: [],
        '#jazzy-navbar': ['data-bs-theme'],
        '#jazzy-sidebar': ['data-bs-theme'],
        '.app-footer': ['data-bs-theme'],
        '#navigation': [],
        '.sidebar-brand': [],
        '#jazzy-actions': [],
    };
    // The classes tweaks add. Others, such as AdminLTE's sidebar-collapse, are left alone.
    const TWEAK_CLASS = /^(bg-body(-secondary|-tertiary)?|text-bg-.+|bg-gradient-.+|text-sm|fixed-header|fixed-footer|compact-mode|border-bottom-0|nav-indent|nav-compact|sticky-top)$/;

    const panel = document.getElementById('jazzy-ui-builder');
    const presets = Object.fromEntries(
        JSON.parse(document.getElementById('jazzy-ui-presets').textContent).map((preset) => [preset.name, preset.tweaks])
    );
    let pending = new AbortController();
    let changes = JSON.parse(document.getElementById('jazzy-ui-tweaks').textContent);

    const get = (key) => key.split('.').reduce((obj, part) => obj && obj[part], changes);

    function set(key, value) {
        const [name, sub] = key.split('.');
        if (sub) {
            changes[name][sub] = value;
        } else {
            changes[name] = value;
        }
    }

    function save() {
        document.cookie = COOKIE + '=' + encodeURIComponent(JSON.stringify(changes)) + '; path=/; SameSite=Lax';
    }

    function reload() {
        sessionStorage.setItem(OPEN, '1');
        location.reload();
    }

    function sync() {
        panel.querySelectorAll('[data-tweak]').forEach(function (el) {
            const value = get(el.dataset.tweak);
            if (el.type === 'checkbox') {
                el.checked = Boolean(value);
            } else if (el.type === 'color') {
                const own = /^#/.test(value);
                el.classList.toggle('active', own);
                if (own) {
                    el.value = value;
                }
            } else if (el.tagName === 'SELECT') {
                el.value = value;
            } else {
                el.classList.toggle('active', el.dataset.value === value);
            }
        });
        panel.querySelectorAll('[data-preset]').forEach(function (el) {
            const tweaks = Object.entries(presets[el.dataset.preset]);
            el.classList.toggle('active', tweaks.every(([key, value]) => changes[key] === value));
        });
    }

    async function preview() {
        // Only the latest choice counts, say while dragging through the colour picker
        pending.abort();
        pending = new AbortController();
        let response;
        try {
            response = await fetch(location.href, {credentials: 'same-origin', signal: pending.signal});
        } catch {
            return;
        }
        if (!response.ok) {
            return reload();
        }
        const text = await response.text().catch(() => null);
        if (text === null) {
            return;
        }
        const fresh = new DOMParser().parseFromString(text, 'text/html');
        Object.entries(TARGETS).forEach(function ([selector, attributes]) {
            const el = document.querySelector(selector);
            const from = fresh.querySelector(selector);
            if (!el || !from) {
                return;
            }
            el.classList.remove(...[...el.classList].filter((name) => TWEAK_CLASS.test(name)));
            el.classList.add(...[...from.classList].filter((name) => TWEAK_CLASS.test(name)));
            attributes.forEach(function (name) {
                if (from.hasAttribute(name)) {
                    el.setAttribute(name, from.getAttribute(name));
                } else {
                    el.removeAttribute(name);
                }
            });
        });
        document.querySelector('#codeBox code').textContent = fresh.querySelector('#codeBox code').textContent;
        changes = JSON.parse(fresh.getElementById('jazzy-ui-tweaks').textContent);
        window.jazzminBrand();
        sync();
    }

    function choose(key, value) {
        set(key, value);
        if (SAVED_IN_BROWSER[key]) {
            // A choice made from the navbar would otherwise hide the new default
            localStorage.removeItem(SAVED_IN_BROWSER[key]);
        }
        if (key + '_theme' in changes) {
            // A new background starts with the colour scheme that reads best on it
            set(key + '_theme', 'auto');
        }
        save();
        if (RELOAD.includes(key.split('.')[0])) {
            reload();
        } else {
            preview();
        }
    }

    panel.querySelectorAll('[data-tweak]').forEach(function (el) {
        el.addEventListener(el.tagName === 'BUTTON' ? 'click' : 'change', function () {
            if (el.type === 'checkbox') {
                choose(el.dataset.tweak, el.checked);
            } else {
                choose(el.dataset.tweak, el.tagName === 'BUTTON' ? el.dataset.value : el.value);
            }
        });
    });

    panel.querySelectorAll('[data-preset]').forEach(function (el) {
        el.addEventListener('click', function () {
            Object.assign(changes, presets[el.dataset.preset]);
            save();
            preview();
        });
    });

    document.getElementById('jazzy-ui-reset').addEventListener('click', function () {
        document.cookie = COOKIE + '=; path=/; max-age=0';
        reload();
    });

    sync();
    if (sessionStorage.getItem(OPEN)) {
        sessionStorage.removeItem(OPEN);
        bootstrap.Offcanvas.getOrCreateInstance(panel).show();
    }
})();
