// Loaded synchronously in <head> so a saved theme applies before first paint.
// With no saved choice, site.css follows the system theme.
(function () {
    'use strict';

    var KEY = 'theme';
    var root = document.documentElement;

    function readSaved() {
        try {
            var value = localStorage.getItem(KEY);
            return value === 'dark' || value === 'light' ? value : 'system';
        } catch (error) {
            return 'system'; // Storage can be blocked.
        }
    }

    function save(theme) {
        try {
            if (theme === 'system') {
                localStorage.removeItem(KEY);
            } else {
                localStorage.setItem(KEY, theme);
            }
        } catch (error) {
            // The choice still applies to this page view.
        }
    }

    function apply(theme) {
        if (theme === 'system') {
            root.removeAttribute('data-theme');
        } else {
            root.setAttribute('data-theme', theme);
        }
    }

    apply(readSaved());

    document.addEventListener('DOMContentLoaded', function () {
        var select = document.getElementById('theme-select');

        select.value = readSaved();
        select.addEventListener('change', function () {
            apply(select.value);
            save(select.value);
        });
        window.addEventListener('storage', function (event) {
            if (event.key === KEY || event.key === null) {
                select.value = readSaved();
                apply(select.value);
            }
        });

        select.parentElement.hidden = false;
    });
})();
