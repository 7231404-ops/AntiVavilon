export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const cors = { 
      "Access-Control-Allow-Origin": "*", 
      "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
      "Content-Type": "application/json" 
    };

    if (request.method === "OPTIONS") {
      return new Response(null, { headers: cors });
    }

    if (request.method === "GET" && url.pathname === "/health") {
      try { 
        await env.DB.prepare("SELECT 1").first(); 
      } catch(e){ 
        return new Response(JSON.stringify({status:"degraded", db: e.message}), {status:500, headers: cors}) 
      }
      return new Response(JSON.stringify({ status: "ok", service: "a18-systems", ts: Date.now() }), { headers: cors });
    }

    if (request.method === "POST" && url.pathname === "/generate") {
      const { company_name, instagram, owner_name } = await request.json();
      if (!company_name || !owner_name) {
        return new Response(JSON.stringify({error:"company_name, owner_name required"}), {status:400, headers:cors});
      }

      const leadId = `lead_${Date.now()}`;
      const greeting = owner_name ? `Сәлеметсіз бе, ${owner_name}!` : `Салем!`;

      const ai = await env.AI.run("@cf/meta/llama-3-8b-instruct", {
        prompt: `Напиши дерзкий B2B питч 20 слов для ${company_name}, владелец ${owner_name}. Упомяни потерю заявок и экономию 1.2млн тг. Язык: русский + казахский.`
      });
      const pitch = ai.response || `${greeting} Для ${company_name} нашли дыру в заявках.`;

      const image = await env.AI.run("@cf/bytedance/stable-diffusion-xl-lightning", {
        prompt: `B2B logistics office, Shymkent city background, dashboard with text ${company_name}`
      });
      
      const fileName = `pitch_${leadId}.png`;
      await env.VIDEO_STORAGE.put(fileName, image, { httpMetadata: {contentType:"image/png"}});

      const videoUrl = `${url.origin}/r2/${fileName}`;
      const landingUrl = `https://offer.a18.kz/v/${leadId}`;

      await env.DB.prepare(
        `INSERT INTO leads (id, company_name, owner_name, instagram, pitch_text, video_url, landing_url, status, created_at) VALUES (?,?,?,?,?,?,?,'GENERATED',datetime('now'))`
      ).bind(leadId, company_name, owner_name, instagram||'', pitch, videoUrl, landingUrl).run();

      return new Response(JSON.stringify({
        success:true, lead_id: leadId, pitch_text: pitch,
        video_url: videoUrl, landing_url: landingUrl,
        wa_message: `${greeting} Записал 15-сек разбор для ${company_name}: ${landingUrl}`
      }), {headers: cors});
    }

    if (url.pathname.startsWith("/r2/")) {
      const key = url.pathname.slice(4);
      const obj = await env.VIDEO_STORAGE.get(key);
      if (!obj) return new Response("Not found", {status:404});
      return new Response(obj.body, {headers: {"Content-Type": obj.httpMetadata.contentType}});
    }

    return new Response(JSON.stringify({error:"Not found"}), {status:404, headers: cors});
  }
}
