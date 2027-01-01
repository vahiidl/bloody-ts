# Server discovery in Bloody TS

Home and Public servers search a built-in list locally. Opening the list or typing a search does not contact a server. Selecting Connect uses the normal identity checks.

TeamSpeak publishes [public test servers](https://community.teamspeak.com/t/8530/1). Bloody TS includes TeamSpeak Public (voice.teamspeak.com), EU East (eu-east-1) and Community (ts-community). It has no affiliation with TeamSpeak.

If ordinary resolution fails for a short name without a dot or port, the helper sends just the name to TeamSpeak’s HTTPS name service. The helper has fallback addresses for those public servers if the service is unavailable. See [nickname.blood](ts3/helper/nickname.blood).
