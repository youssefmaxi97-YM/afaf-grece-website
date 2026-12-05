import type { APIRoute } from "astro";

export const prerender = false;

const BACKEND_ORIGIN = import.meta.env.BACKEND_ORIGIN || "http://127.0.0.1:8000";

export const ALL: APIRoute = async ({ params, request }) => {
  const path = params.path || "";
  const url = new URL(request.url);
  const targetUrl = `${BACKEND_ORIGIN}/api/${path}${url.search}`;

  const headers = new Headers();
  const contentType = request.headers.get("content-type");
  const cartId = request.headers.get("x-cart-id");
  if (contentType) headers.set("content-type", contentType);
  if (cartId) headers.set("x-cart-id", cartId);

  const init: RequestInit = {
    method: request.method,
    headers,
  };
  if (request.method !== "GET" && request.method !== "HEAD") {
    init.body = await request.arrayBuffer();
  }

  const upstream = await fetch(targetUrl, init);
  const resHeaders = new Headers();
  const upstreamType = upstream.headers.get("content-type");
  if (upstreamType) resHeaders.set("content-type", upstreamType);

  return new Response(upstream.body, {
    status: upstream.status,
    headers: resHeaders,
  });
};
