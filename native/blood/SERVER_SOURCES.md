# Server discovery in Bloody TS

## Bundled public servers

[TeamSpeak’s connection troubleshooting guide](https://community.teamspeak.com/t/8530/1) by TS.ChrisR explicitly directs readers to try two TeamSpeak test servers. The first post is also available as [Discourse JSON](https://community.teamspeak.com/t/8530.json). Its HTML table pairs each domain or server nickname with a numeric endpoint and a TS6 invitation link. The client includes only the following connection facts.

| Display name | Address used | Basis |
| --- | --- | --- |
| TeamSpeak Public | `voice.teamspeak.com` | First test server. [Forum discussion of the server name](https://community.teamspeak.com/t/34881/7) |
| TeamSpeak EU East | `eu-east-1` | Official community server. The server itself reports this address. Joined as a guest on 31 December 2026. |
| TeamSpeak Community | `ts-community` | Second test server. Joined as a guest on 31 December 2026. |

The last two are TeamSpeak short names. The connection helper asks `https://named.myteamspeak.com/lookup?name=NAME` once per connection, only for a name without a dot or port that ordinary name resolution does not know. The request holds nothing but the name. When that service does not answer, the helper uses the addresses it reported on 31 December 2026 for these official servers. The North American and Asian official servers are published only as invite codes that the official client can open.

The labels describe TeamSpeak’s published servers. Bloody TS has no affiliation with TeamSpeak. The publication invites test connections. No permission to copy forum material or syndicate a server database is assumed. The app ships three address/name pairs in `public_servers()`, with no logos, forum text, activity counts, uptime estimates or bundled identity pins. The addresses can change. A first connection still goes through the normal helper and saves the observed identity only on success.

## Directory limitations

* TeamSpeak describes its [Weblist service](https://community.teamspeak.com/t/37585) separately from the public voice server. I found no documented public read API with redistribution terms for desktop clients in the TeamSpeak material reviewed. A native client’s server browser does not establish such permission.
* [TeamSpeak-Servers.org API documentation](https://teamspeak-servers.org/help/api/) describes keyed per-server detail and voting operations, including JSON responses, under the site’s [terms](https://teamspeak-servers.org/terms/). I found no anonymous bulk listing contract there. No application or server keys are used.
* [TSViewer’s FAQ](https://www.tsviewer.com/index.php?page=faq) describes registered server displays and embedding. Its public list is an HTML browser, and I found no license or documented anonymous bulk feed for republishing those listings.

Home and Public servers both use the same local official test addresses. Public search matches names and addresses locally. Broader community discovery is unavailable. The UI states that limitation. Nothing fetches a directory on launch, on opening Browse, or on typing. There is no remote loading state, cache, subprocess, telemetry or offline retry for this static directory. Any future live source needs published access terms and format, an explicit open action, a separate bounded worker, strict validation, timeout and cache. Connecting to a chosen server is a separate explicit action.
