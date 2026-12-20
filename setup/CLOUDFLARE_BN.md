# loverat.cv-তে KashemAI প্রকাশ: Cloudflare Tunnel নির্দেশিকা

এই ধাপটি মূল Python dependency setup থেকে আলাদা রাখা হয়েছে। শুধু domain Cloudflare-এ যুক্ত থাকলেই আপনার কম্পিউটারের KashemAI server ইন্টারনেটে প্রকাশিত হয় না। একটি Cloudflare Tunnel, তার token এবং Public Hostname route দরকার।

## আগে যা নিশ্চিত করবেন

1. KashemAI-এর নিজের tokenizer ও SFT checkpoint তৈরি আছে। এই repository-র local chat server checkpoint এবং tokenizer ছাড়া চালু হয় না।
2. সার্ভারটি `127.0.0.1:8765`-এ localhost-only অবস্থায় চালু হচ্ছে।
3. প্রথমে local browser-এ `http://127.0.0.1:8765` পরীক্ষা করুন।

## Cloudflare Dashboard-এ Tunnel তৈরি

1. Cloudflare Dashboard → **Zero Trust** → **Networks** → **Tunnels** খুলুন।
2. **Create a tunnel** বেছে `kashem-ai` নামে tunnel তৈরি করুন।
3. আপনার OS-এর `cloudflared` connector নির্দেশনা থেকে Tunnel token নিন। Token কাউকে দেবেন না এবং GitHub-এ commit করবেন না।
4. Tunnel-এর **Public Hostname**-এ `loverat.cv` (অথবা আপনার পছন্দের `ai.loverat.cv`) যোগ করুন।
5. Service type `HTTP`, URL `127.0.0.1:8765` দিন এবং Save করুন। Dashboard DNS route তৈরি/পরিচালনা করবে।
6. Tunnel connector অনলাইন হলে hostname পরীক্ষা করুন।

## নিরাপত্তা

- `cloudflared`-কে শুধু localhost origin-এ পাঠান; KashemAI server-কে `0.0.0.0`-এ bind করবেন না।
- Cloudflare Access দিয়ে hostname-এ sign-in policy দিন, বিশেষ করে AI interface ব্যক্তিগত হলে।
- Tunnel token `.ps1`, `.sh`, `.env` tracked file, screenshot, issue বা chat-এ রাখবেন না।
- এই installer DNS record বা Cloudflare account settings নিজে থেকে বদলায় না।
- আপনার app যদি authentication ছাড়া থাকে, Cloudflare Access/অন্য authentication layer ছাড়া public hostname উন্মুক্ত করবেন না।

Cloudflare-এর বর্তমান Tunnel setup নির্দেশিকা: https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/local-management/create-local-tunnel/

Windows service নির্দেশিকা: https://developers.cloudflare.com/tunnel/features/locally-managed-tunnels/as-a-service/windows/
