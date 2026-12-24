# Meta Muse / Meta account routing

Reviewed 2026-12-24 (SGT).

Muse uses the official `muse.ai` entry and Meta accounts. The existing AI-Services list already includes `meta.ai`, covering Meta AI chat gateways. The official Muse landing page served HTTP 200; its public Content-Security-Policy names `auth.meta.com`, `*.od.auth.meta.com`, `accountscenter.meta.com`, `www.facebook.com`, `web.facebook.com`, `connect.facebook.net`, and a number of dedicated `metaaiusercontent.com` subdomains. This proves declared service relationships, not that every host is requested during a particular login session. `accountscenter.facebook.com` is the shared Facebook account-management hostname. Route these entry/login/AI content domains through AI-Services, including the shared exact Facebook hosts, while preserving existing earlier exceptions and ad blocking. Do not add the entire `facebook.com`, `meta.com`, `instagram.com`, `fbcdn.net` or other shared CDN suffixes just for Muse. The root Facebook domain and unrelated services remain unchanged.

- Official [Muse website](https://muse.ai/)
- [Meta Muse product information](https://ai.meta.com/muse/)
- [Meta account and sign-in](https://www.meta.com/account/)
- [Meta account settings and security](https://www.meta.com/help/accounts-center/841741830388205/)
- Public page HTTP200 and Content-Security-Policy host references rechecked directly on 2026-12-24 without sending credentials or saving cookies. Only the host relationships described above are recorded.

Use the repository's explanation tool and the installed Surge request log to compare the policy and actual outbound node for a normal login. Avoid repeated login attempts, use one trusted connection, and do not change profile region or bypass login security. An unknown login session is not proven to be a proxy artifact; the identity of an unrecognized device requires separate account-side verification. This maintenance does not perform authenticated login or change account-security settings. Local read-only routing checks distinguish observed requests from predicted policy matching; existing sessions and cached subscriptions may still use earlier routes until refreshed.

## Account-center gateway follow-up

The account-center page also requests `gateway.accountscenter.meta.com`. The exact `DOMAIN,accountscenter.meta.com` rule does not cover subdomains. Add only this observed gateway host as an exact AI-Services rule; keep unrelated `meta.com` hosts and arbitrary account-center subdomains outside the addition. This brings the local Muse/login additions to nine rules. The gateway observation supports routing coverage, not a claim that it causes a regional-access denial.

A login-activity page showing a US location is not proof that Muse grants regional/account access. A Muse `/access` region/waitlist page must be distinguished from network reachability. The service's eligibility decision and the identity of another account session cannot be diagnosed from rule matching alone. Do not claim that adding a rule bypasses eligibility, that an unknown session is benign, or that a waitlist has been joined. This follow-up does not change private profiles, credentials, nodes or account-security settings.
