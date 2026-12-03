/* Быстрые подсказки поиска. Запрос к /search/suggest/ выполняется
   не чаще одного раза в 300 мс, минимальная длина запроса - 2 символа.
   При отключённом JS обычная отправка формы продолжает работать. */
(function () {
    'use strict';

    var input = document.getElementById('site-search-input');
    var box = document.getElementById('search-suggest');
    if (!input || !box) { return; }

    var timer = null;
    var controller = null;

    function hide() { box.hidden = true; box.innerHTML = ''; }

    function render(items) {
        if (!items.length) { hide(); return; }
        box.innerHTML = items.map(function (it) {
            return '<a href="' + it.url + '" role="option">' +
                   '<span class="sg-type">' + it.type + '</span>' +
                   escapeHtml(it.title) + '</a>';
        }).join('');
        box.hidden = false;
    }

    function escapeHtml(s) {
        return String(s).replace(/[&<>"']/g, function (c) {
            return { '&': '&amp;', '<': '&lt;', '>': '&gt;',
                     '"': '&quot;', "'": '&#39;' }[c];
        });
    }

    function query(value) {
        if (controller) { controller.abort(); }
        controller = new AbortController();
        fetch('/search/suggest/?q=' + encodeURIComponent(value),
              { signal: controller.signal, headers: { 'X-Requested-With': 'fetch' } })
            .then(function (r) { return r.ok ? r.json() : { results: [] }; })
            .then(function (data) { render(data.results || []); })
            .catch(function () { /* отмена запроса не является ошибкой */ });
    }

    input.addEventListener('input', function () {
        var value = input.value.trim();
        clearTimeout(timer);
        if (value.length < 2) { hide(); return; }
        timer = setTimeout(function () { query(value); }, 300);
    });

    // Навигация по подсказкам стрелками
    input.addEventListener('keydown', function (e) {
        if (box.hidden) { return; }
        if (e.key === 'ArrowDown') {
            e.preventDefault();
            var first = box.querySelector('a');
            if (first) { first.focus(); }
        }
    });

    box.addEventListener('keydown', function (e) {
        var links = Array.prototype.slice.call(box.querySelectorAll('a'));
        var i = links.indexOf(document.activeElement);
        if (e.key === 'ArrowDown') { e.preventDefault(); (links[i + 1] || links[0]).focus(); }
        if (e.key === 'ArrowUp') {
            e.preventDefault();
            if (i <= 0) { input.focus(); } else { links[i - 1].focus(); }
        }
    });

    document.addEventListener('click', function (e) {
        if (!box.contains(e.target) && e.target !== input) { hide(); }
    });
}());
