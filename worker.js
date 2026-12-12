// the hub lives at saintmarzi-repos.freebuff.site. the old name redirects to it,
// so an old url keeps working. everything else is served from public/.
const OLD_HOST = "saintmeter.freebuff.site";
// these pages are written without a trailing slash. the server answers both.
const PAGES = new Set(["/saintmeter", "/privacy", "/terms", "/accessibility"]);
const NEW_HOST = "saintmarzi-repos.freebuff.site";

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === OLD_HOST || url.hostname === "www." + OLD_HOST) {
      return Response.redirect("https://" + NEW_HOST + url.pathname + url.search, 301);
    }
    if (PAGES.has(url.pathname)) {
      const inner = new URL(request.url);
      inner.pathname = url.pathname + "/";
      const page = await env.ASSETS.fetch(new Request(inner.toString(), request));
      if (page.status === 200) return page;
    }
    const res = await env.ASSETS.fetch(request);
    if (res.status !== 404) return res;
    // a wrong url gets the site's own page, not the host's default one
    const page = await env.ASSETS.fetch(new URL("/404.html", request.url).toString());
    if (!page.ok) return res;
    return new Response(page.body, { status: 404, headers: page.headers });
  },
};
