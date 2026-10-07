"""Netlify Functions, Identity, Blobs, and Database files for a generated site."""

from __future__ import annotations

NETLIFY_DEPENDENCIES = {
    "@netlify/blobs": "^11.1.3",
    "@netlify/database": "^2.0.1",
    "@netlify/identity": "^2.0.0",
}


def contact_function() -> str:
    return """import { getStore } from "@netlify/blobs";
import { getDatabase } from "@netlify/database";

const EMAIL = /^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/;

export default async (req) => {
  if (req.method !== "POST") {
    return new Response("Method not allowed", { status: 405 });
  }
  const data = await readBody(req);
  if (data.company_website) {
    return reply(req, { ok: true, id: "ignored" }, 200);
  }
  const name = String(data.name || "").trim();
  const email = String(data.email || "").trim();
  const phone = String(data.phone || "").trim();
  const extras = ["place", "timing", "deadline", "seat_date"]
    .map((key) => {
      const value = String(data[key] || "").trim();
      return value ? key.replaceAll("_", " ") + ": " + value : "";
    })
    .filter(Boolean)
    .join("\\n");
  const message = [String(data.message || "").trim(), extras].filter(Boolean).join("\\n");
  if (name.length < 2 || !EMAIL.test(email) || message.length < 10) {
    return reply(req, { ok: false, error: "Name, a real email, and a message of at least 10 characters are required." }, 400);
  }
  const id = crypto.randomUUID();
  const record = {
    id,
    name,
    email,
    phone,
    message,
    page: String(data.page || "/contact"),
    created_at: new Date().toISOString(),
  };
  const store = getStore("leads");
  await store.set(id, JSON.stringify(record));
  try {
    const db = getDatabase();
    await db.sql`INSERT INTO leads (id, name, email, phone, message, page) VALUES (${id}, ${name}, ${email}, ${phone}, ${message}, ${record.page})`;
  } catch (err) {
    console.error("lead saved to blobs; database insert skipped", err && err.message);
  }
  return reply(req, { ok: true, id }, 200);
};

async function readBody(req) {
  const type = req.headers.get("content-type") || "";
  if (type.includes("application/json")) {
    return await req.json();
  }
  const form = await req.formData();
  return Object.fromEntries(form.entries());
}

function reply(req, payload, status) {
  const accept = req.headers.get("accept") || "";
  if (accept.includes("application/json")) {
    return Response.json(payload, { status });
  }
  const target = payload.ok ? "/contact?sent=1" : "/contact?sent=0";
  return Response.redirect(new URL(target, req.url), 303);
}
"""


def inbox_function() -> str:
    return """import { getStore } from "@netlify/blobs";
import { getUser } from "@netlify/identity";

export default async () => {
  const user = await getUser();
  const roles = (user && user.roles) || [];
  if (!user || !roles.includes("admin")) {
    return new Response("Unauthorized", { status: 401 });
  }
  const store = getStore("leads");
  const leads = [];
  let cursor;
  do {
    const page = await store.list({ cursor, paginate: true });
    for (const blob of page.blobs || []) {
      const value = await store.get(blob.key, { type: "json" });
      if (value) leads.push(value);
      if (leads.length >= 100) break;
    }
    cursor = page.nextCursor;
  } while (cursor && leads.length < 100);
  leads.sort((a, b) => String(b.created_at).localeCompare(String(a.created_at)));
  return Response.json({ leads });
};
"""


def session_function() -> str:
    return """import { login, logout, verifyRequestOrigin } from "@netlify/identity";

export default async (req) => {
  verifyRequestOrigin(req);
  if (req.method !== "POST") {
    return new Response("Method not allowed", { status: 405 });
  }
  const body = await req.json();
  if (body.action === "logout") {
    await logout();
    return Response.json({ ok: true });
  }
  const email = String(body.email || "").trim();
  const password = String(body.password || "");
  if (!email || !password) {
    return Response.json({ ok: false, error: "Email and password are required." }, { status: 400 });
  }
  try {
    await login(email, password);
  } catch (err) {
    return Response.json({ ok: false, error: "Those credentials were not accepted." }, { status: 401 });
  }
  return Response.json({ ok: true });
};
"""


def identity_signup_function() -> str:
    return """import { admin } from "@netlify/identity";

export default {
  async userSignup(event) {
    const users = await admin.listUsers();
    const hasAdmin = users.some((user) => {
      const roles = (user.app_metadata && user.app_metadata.roles) || (user.appMetadata && user.appMetadata.roles) || [];
      return roles.includes("admin");
    });
    if (hasAdmin) return;
    return {
      user: {
        ...event.user,
        appMetadata: {
          ...(event.user.appMetadata || {}),
          roles: ["admin"],
        },
      },
    };
  },
};
"""


def migration_sql() -> str:
    return """CREATE TABLE leads (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT NOT NULL,
  phone TEXT,
  message TEXT NOT NULL,
  page TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
"""
