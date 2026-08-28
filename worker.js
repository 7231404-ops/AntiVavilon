export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const target = "https://tracker.a18.systems" + url.pathname + url.search;
    return fetch(target, {
      method: request.method,
      headers: request.headers
    });
  }
};