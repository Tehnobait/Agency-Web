/* Мобильное меню, подменю и поведение форм.
   Сайт полностью работоспособен и при отключённом JavaScript. */
(function () {
    'use strict';

    // Мобильное меню
    var toggle = document.querySelector('.nav-toggle');
    var nav = document.getElementById('main-nav');

    if (toggle && nav) {
        toggle.addEventListener('click', function () {
            var open = nav.classList.toggle('is-open');
            toggle.setAttribute('aria-expanded', String(open));
            toggle.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
        });
    }

    // Выпадающее подменю (работает с клавиатуры)
    document.querySelectorAll('.sub-toggle').forEach(function (btn) {
        btn.addEventListener('click', function () {
            var menu = btn.parentElement.querySelector('.sub-menu');
            if (!menu) { return; }
            var open = menu.classList.toggle('is-open');
            btn.setAttribute('aria-expanded', String(open));
        });
    });
        document.addEventListener('click', function (e) {
        if (!e.target.closest('.has-sub')) {
            document.querySelectorAll('.sub-menu.is-open').forEach(function (m) {
                m.classList.remove('is-open');
            });
        }
    });


    // Закрытие подменю и подсказок поиска клавишей Escape
    document.addEventListener('keydown', function (e) {
        if (e.key !== 'Escape') { return; }
        document.querySelectorAll('.sub-menu.is-open').forEach(function (m) {
            m.classList.remove('is-open');
        });
        var sg = document.getElementById('search-suggest');
        if (sg) { sg.hidden = true; }
    });

    // Защита от повторной отправки формы
    document.querySelectorAll('form.form').forEach(function (form) {
        form.addEventListener('submit', function () {
            var btn = form.querySelector('button[type="submit"]');
            if (btn) {
                setTimeout(function () {
                    btn.disabled = true;
                    btn.dataset.text = btn.textContent;
                    btn.textContent = 'Отправляем...';
                }, 0);
            }
        });
    });

    // Перевод фокуса на первое поле с ошибкой
    var firstError = document.querySelector('.has-error input, .has-error select, .has-error textarea');
    if (firstError) {
        firstError.setAttribute('aria-invalid', 'true');
        firstError.focus({ preventScroll: false });
    }

    // Минимальная дата мероприятия - сегодня
    document.querySelectorAll('input[type="date"]').forEach(function (input) {
        if (!input.min) {
            input.min = new Date().toISOString().slice(0, 10);
        }
    });

    // Автоскрытие информационных сообщений через 8 секунд
    document.querySelectorAll('.alert-success').forEach(function (box) {
        setTimeout(function () { box.hidden = true; }, 8000);
    });
}());
