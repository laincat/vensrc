// Appended to the private CLI observer only for the reviewed Picacg account run.
const picacgLoginUrl = "https://picaapi.picacomic.com/auth/sign-in";

function observePicacgLogin(emit, stage, method, url, response, body) {
  if (stage !== "account.login" || method !== "POST" || url !== picacgLoginUrl) return;
  const send = (httpStatus, tokenPresent, errorCategory) =>
    emit({ event: "login.diagnostic", stage, httpStatus, present: tokenPresent, category: errorCategory });
  if (!response) return send(null, null, "no_response");
  // Fetch retains the final URL and redirect information. Do not label an edge or other host's status as Picacg's login response.
  if (response.redirected || response.url !== picacgLoginUrl || response.status === 407 ||
      response.headers.has("proxy-authenticate") || response.headers.has("via") ||
      response.headers.get("cf-mitigated") === "challenge") {
    return send(null, null, "unverified_response");
  }
  const status = response.status;
  let data;
  try { data = JSON.parse(body.toString("utf8")); }
  catch {
    return send(status, null, status === 401 || status === 403 ? "http_denied" : "non_json");
  }
  const token = typeof data?.data?.token === "string" && data.data.token.trim().length > 0;
  if (status === 401 || status === 403) return send(status, token, "http_denied");
  if (status !== 200) return send(status, token, "unexpected_status");
  return send(status, token, token ? null : "missing_token");
}
