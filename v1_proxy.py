from aiohttp import web, ClientSession
async def proxy(request):
    async with ClientSession() as s:
        url=f"http://127.0.0.1:9005{request.path_qs}"
        async with s.request(request.method, url, headers={k:v for k,v in request.headers.items() if k.lower()!='host'}, data=await request.read()) as r:
            return web.Response(status=r.status, body=await r.read(), headers=r.headers)
app=web.Application()
app.router.add_route("*","/v1/{tail:.*}",proxy)
web.run_app(app,host="127.0.0.1",port=9006)
