const REVIEW_COOKIE = "__Host-lamalice-review";
const REVIEW_MEDIA = "/assets/img/formats-revue/";
const TOKEN_PATTERN = /^[a-f0-9]{64}$/;
const encoder = new TextEncoder();

const landing = `<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Aperçu de La Malice</title></head><body>
<p id="status">Ouverture de l’aperçu privé…</p>
<script>
(async () => {
  const status = document.getElementById("status");
  const key = location.hash.slice(1);
  if (!/^[a-f0-9]{64}$/.test(key)) {
    status.textContent = "Ouvrez le lien complet reçu pour accéder à l’aperçu.";
    return;
  }
  try {
    const response = await fetch("/revue", { method: "POST", body: key });
    if (!response.ok) throw new Error();
    location.replace("/");
  } catch {
    status.textContent = "Ce lien de revue n’a pas pu être ouvert.";
  }
})();
</script></body></html>`;

async function matchesKey(value, secret) {
  if (!TOKEN_PATTERN.test(value || "") || !TOKEN_PATTERN.test(secret || "")) return false;
  const [presented, expected] = await Promise.all(
    [value, secret].map(key => crypto.subtle.digest("SHA-256", encoder.encode(key))),
  );
  return crypto.subtle.timingSafeEqual(presented, expected);
}

function previewResponse(body, init = {}, sensitive = false) {
  const headers = new Headers(init.headers);
  headers.set("X-Robots-Tag", "noindex, nofollow");
  headers.set("Referrer-Policy", "no-referrer");
  if (sensitive) headers.set("Cache-Control", "private, no-store");
  return new Response(body, { ...init, headers });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;
    async function acceptsKey(value) {
      return await matchesKey(value, env.REVIEW_KEY) || await matchesKey(value, env.REVIEW_SHARE_KEY);
    }
    if (path === "/revue" && request.method === "POST") {
      const suppliedKey = await request.text();
      if (request.headers.get("Origin") !== url.origin ||
          !await acceptsKey(suppliedKey)) {
        return previewResponse(null, { status: 403 }, true);
      }
      return previewResponse(null, {
        status: 204,
        headers: {
          "Set-Cookie": `${REVIEW_COOKIE}=${suppliedKey}; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=1209600`,
        },
      }, true);
    }
    const head = request.method === "HEAD";
    if (!head && request.method !== "GET") return previewResponse(null, { status: 405 });
    if (path === "/revue") {
      return previewResponse(head ? null : landing, {
        headers: { "Content-Type": "text/html; charset=utf-8" },
      }, true);
    }
    const isHome = path === "/" || path === "/index.html";
    const isReviewMedia = path.startsWith(REVIEW_MEDIA) && /^[a-z0-9-]+\.webp$/.test(path.slice(REVIEW_MEDIA.length));
    const isPublicAsset = /^\/assets\/img\/(?:[a-z0-9-]+\.(?:png|webp|avif)|instagram\/[a-z0-9-]+\.jpg)$/.test(path);
    const isCandidateThumbnail = /^\/assets\/img\/hatcast\/[a-f0-9-]+\.jpg$/.test(path);
    const isFestival = path === "/festival-impro-malice-2026" || path === "/festival-impro-malice-2026.html";
    if (!isHome && !isReviewMedia && !isPublicAsset && !isCandidateThumbnail && !isFestival && path !== "/favicon.png") {
      return previewResponse(null, { status: 404 }, true);
    }

    const cookie = (request.headers.get("Cookie") || "").split(/;\s*/)
      .find(entry => entry.startsWith(REVIEW_COOKIE + "="));
    const authorized = await acceptsKey(cookie?.slice(REVIEW_COOKIE.length + 1));
    if ((isReviewMedia || isCandidateThumbnail) && !authorized) return previewResponse(null, { status: 404 }, true);

    const target = new URL(url.origin);
    if (isHome) target.pathname = authorized ? "/__candidat/index.html" : "/index.html";
    else if (authorized) target.pathname = "/__candidat" + (isFestival ? "/festival-impro-malice-2026.html" : path);
    else if (isReviewMedia) target.pathname = "/__revue" + path;
    else if (isFestival) target.pathname = "/festival-impro-malice-2026.html";
    else target.pathname = path;

    const response = await env.ASSETS.fetch(new Request(target, { method: request.method }));
    const seoTitle = "La Malice | Spectacles d’improvisation au Pays basque";
    const seoDescription = "Une idée de sortie au Pays basque ? Retrouvez les prochaines dates des spectacles de théâtre d’improvisation de La Malice : matchs, cabarets et formats longs.";
    let body = response.body;
    if (isHome && !head && response.ok && !authorized) {
      const rw = new HTMLRewriter()
        .on("title", { element(e) { e.setInnerContent(seoTitle); } })
        .on('meta[name="description"], meta[property="og:description"]', { element(e) { e.setAttribute("content", seoDescription); } })
        .on('meta[property="og:title"]', { element(e) { e.setAttribute("content", seoTitle); } })
        .on('meta[property="og:image"]', { element(e) { e.setAttribute("content", "https://www.la-malice.fr/assets/img/accueil-briscous.webp"); } })
        .on('meta[property="og:image:alt"]', { element(e) { e.setAttribute("content", "Trois membres de La Malice jouent ensemble sur la scène de Briscous."); } });
      body = rw.transform(response).body;
    }
    const headers = new Headers(response.headers);
    if (isHome && !head) { headers.delete("content-length"); headers.delete("etag"); }
    return previewResponse(body, {
      status: response.status,
      headers,
    }, authorized || isHome || isReviewMedia);
  },
};
