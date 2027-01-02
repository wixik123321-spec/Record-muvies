/** Web Push без бібліотек: шифрування RFC 8291 (aes128gcm) і підпис VAPID RFC 8292. */
const enc = new TextEncoder(), P = { namedCurve: "P-256" };
export const b64 = (b) => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const raw = (s) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0));
const join = (...a) => new Uint8Array(a.flatMap((x) => [...new Uint8Array(x)]));
const hkdf = async (salt, key, info, len) => crypto.subtle.deriveBits({ name: "HKDF", hash: "SHA-256", salt, info }, await crypto.subtle.importKey("raw", key, "HKDF", false, ["deriveBits"]), len * 8);

export async function newKeys() {
  const k = await crypto.subtle.generateKey({ name: "ECDSA", ...P }, true, ["sign", "verify"]);
  return { priv: await crypto.subtle.exportKey("jwk", k.privateKey), pub: b64(await crypto.subtle.exportKey("raw", k.publicKey)) };
}

export async function seal({ p256dh, auth }, text) {
  const theirs = raw(p256dh), mine = await crypto.subtle.generateKey({ name: "ECDH", ...P }, true, ["deriveBits"]), pub = await crypto.subtle.exportKey("raw", mine.publicKey);
  const shared = await crypto.subtle.deriveBits({ name: "ECDH", public: await crypto.subtle.importKey("raw", theirs, { name: "ECDH", ...P }, false, []) }, mine.privateKey, 256);
  const ikm = await hkdf(raw(auth), shared, join(enc.encode("WebPush: info\0"), theirs, pub), 32), salt = crypto.getRandomValues(new Uint8Array(16));
  const key = await crypto.subtle.importKey("raw", await hkdf(salt, ikm, enc.encode("Content-Encoding: aes128gcm\0"), 16), "AES-GCM", false, ["encrypt"]);
  const body = await crypto.subtle.encrypt({ name: "AES-GCM", iv: await hkdf(salt, ikm, enc.encode("Content-Encoding: nonce\0"), 12) }, key, join(enc.encode(text), [2]));
  return join(salt, [0, 0, 16, 0, 65], pub, body);
}

export async function sign(keys, endpoint, sub, now = Date.now()) {
  const part = (o) => b64(enc.encode(JSON.stringify(o))), t = part({ typ: "JWT", alg: "ES256" }) + "." + part({ aud: new URL(endpoint).origin, exp: Math.floor(now / 1000) + 12 * 3600, sub });
  const key = await crypto.subtle.importKey("jwk", keys.priv, { name: "ECDSA", ...P }, false, ["sign"]);
  return `vapid t=${t}.${b64(await crypto.subtle.sign({ name: "ECDSA", hash: "SHA-256" }, key, enc.encode(t)))}, k=${keys.pub}`;
}

/** Повертає HTTP-код служби сповіщень: 404 і 410 означають, що підписки вже немає. */
export async function push(keys, sub, origin, msg) {
  const r = await fetch(sub.endpoint, { method: "POST", body: await seal(sub.keys, JSON.stringify(msg)), headers: { authorization: await sign(keys, sub.endpoint, origin), "content-encoding": "aes128gcm", "content-type": "application/octet-stream", ttl: "1800", urgency: "high" } });
  return r.status;
}
