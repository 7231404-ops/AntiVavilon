/**
 * Модуль отслеживания пользовательских действий (Яндекс Метрика + GA4)
 */
(function () {
  'use strict';

  // Конфигурация счетчиков (замените номер на ваш реальный)
  const CONFIG = {
    YANDEX_METRIKA_ID: 12345678,
    DEBUG_MODE: true
  };

  /**
   * Диспетчер отправки событий в аналитические системы
   */
  function trackEvent(eventName, params) {
    if (!eventName) return;
    params = params || {};

    if (CONFIG.DEBUG_MODE) {
      console.log('[Tracker] Фиксация события:', eventName, params);
    }

    // Отправка цели в Яндекс Метрику
    if (typeof window.ym === 'function' && CONFIG.YANDEX_METRIKA_ID) {
      try {
        window.ym(CONFIG.YANDEX_METRIKA_ID, 'reachGoal', eventName, params);
      } catch (err) {
        console.error('[Tracker] Ошибка Яндекс Метрики:', err);
      }
    }

    // Отправка события в Google Analytics 4
    if (typeof window.gtag === 'function') {
      try {
        window.gtag('event', eventName, params);
      } catch (err) {
        console.error('[Tracker] Ошибка GA4:', err);
      }
    }
  }

  window.trackCustomEvent = trackEvent;

  document.addEventListener('DOMContentLoaded', function () {
    // 1. Отслеживание кликов по кнопкам и ссылкам
    document.addEventListener('click', function (event) {
      const target = event.target.closest('[data-track-event]');
      if (!target) return;

      const eventName = target.getAttribute('data-track-event');
      const category = target.getAttribute('data-track-category') || 'click';
      const label = target.getAttribute('data-track-label') || target.innerText.trim();

      trackEvent(eventName, { category: category, label: label });
    });

    // 2. Отслеживание отправки форм
    document.addEventListener('submit', function (event) {
      const form = event.target.closest('form[data-track-form]');
      if (!form) return;

      const eventName = form.getAttribute('data-track-form') || 'form_submission';
      const formId = form.getAttribute('id') || 'unnamed_form';

      trackEvent(eventName, { category: 'form', form_id: formId });
    });
  });
})();
