export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    // 1. Если просят видео/картинки/файлы (начинается с /cases/ или имеет расширение) — отдаем из папки public
    if (url.pathname.startsWith('/cases/') || url.pathname.includes('.')) {
      if (env.ASSETS) {
        return env.ASSETS.fetch(request);
      }
    }

    // 2. Всё остальное (API) — отправляем на tracker
    const target = "https://tracker.a18.systems" + url.pathname + url.search;
    return fetch(target, {
      method: request.method,
      headers: request.headers
    });
  }
};
