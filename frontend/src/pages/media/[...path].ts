import type { APIRoute } from "astro";

export const prerender = false;

const BACKEND_ORIGIN = import.meta.env.BACKEND_ORIGIN || "http://127.0.0.1:8000";

export const GET: APIRoute = async ({ params, request }) => {
  const path = params.path || "";
  const url = new URL(request.url);
  const targetUrl = `${BACKEND_ORIGIN}/media/${path}${url.search}`;

  const upstream = await fetch(targetUrl);
  const resHeaders = new Headers();
  const upstreamType = upstream.headers.get("content-type");
  if (upstreamType) resHeaders.set("content-type", upstreamType);
  resHeaders.set("cache-control", "public, max-age=86400");

  return new Response(upstream.body, {
    status: upstream.status,
    headers: resHeaders,
  });
};
