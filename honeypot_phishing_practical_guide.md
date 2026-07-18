Hands-On Practical Guide: Honeypot Deployment & Phishing Email Analysis
This guide gives real, hands-on projects you can actually run, capture real output from.


Part 1 — Deploy a Cowrie SSH/Telnet Honeypot
Cowrie is a medium-interaction honeypot that logs attacker commands, credentials, and behaviour. It's the standard tool used for this kind of portfolio project.
Step 1: Get a VM
Use one of these (pick whichever you already have access to):

A free-tier cloud VM (AWS Free Tier t2.micro, Oracle Cloud Free Tier, or a $5/mo DigitalOcean droplet)
A local VirtualBox/VMware Ubuntu 22.04 VM (if you want it isolated from your home network, this is safer)

Important safety note: never expose a honeypot on your home router's real SSH port, and never run it on a machine that also holds personal data. Use a throwaway cloud VM or an isolated VM.
Step 2: Install Docker
sudo apt update && sudo apt install -y docker.io docker-compose

sudo systemctl enable --now docker
Step 3: Deploy Cowrie via Docker
docker pull cowrie/cowrie

docker run -d \

  -p 2222:2222 \

  -p 2223:2223 \

  --name cowrie \

  cowrie/cowrie

This exposes Cowrie's fake SSH on port 2222 (map to real port 22 later once you've verified it works, using -p 22:2222, so real attackers scanning the internet actually connect to the honeypot).
Step 4: Verify it's running
docker logs cowrie

ssh -p 2222 root@<your-vm-ip>

You should be dropped into a fake shell. Try a command like ls or whoami — Cowrie logs everything you type.
Step 5: Let it run and collect real attacker traffic
Once mapped to port 22 (real SSH port), automated bots scanning the internet will find it within hours — this is normal internet background noise (mass scanning happens constantly). Leave it running for 3–7 days.
Step 6: Pull and analyze the logs
docker exec cowrie cat /cowrie/cowrie-git/var/log/cowrie/cowrie.json > cowrie_logs.json

Each line is a JSON event. Useful things to extract:

# Top attacker source IPs

cat cowrie_logs.json | jq -r 'select(.eventid=="cowrie.session.connect") | .src_ip' | sort | uniq -c | sort -rn | head -20

# Usernames and passwords attempted (credential-stuffing patterns)

cat cowrie_logs.json | jq -r 'select(.eventid=="cowrie.login.failed") | "\(.username):\(.password)"' | sort | uniq -c | sort -rn | head -20

# Commands attackers ran once "inside"

cat cowrie_logs.json | jq -r 'select(.eventid=="cowrie.command.input") | .input' | sort | uniq -c | sort -rn | head -20
Step 7: Write up findings (this is the actual portfolio value)
Create FINDINGS.md with real numbers from your own logs, e.g.:

Total connection attempts over N days
Top 10 source IPs (note: don't publish full IPs of real people/orgs if privacy-sensitive — geolocate them instead, e.g. "62% of attempts originated from Chinese and Russian IP ranges" using geoiplookup)
Most common username/password pairs tried (shows real-world credential-stuffing patterns — usually root/admin with common weak passwords)
Any interesting commands attackers tried to run (e.g. attempts to download malware via wget/curl, disable firewalls, etc.)
What to push to GitHub
honeypot-project/

├── README.md              (what you did, why, tools used)

├── docker-compose.yml      (your actual config)

├── FINDINGS.md             (your real analysis with numbers/charts)

├── sample_logs.json        (a redacted/sanitized sample of real logs)

└── analysis_queries.sh     (the jq commands you used)


Part 2 — Phishing Email Header Analysis
Step 1: Get a real (safe) phishing sample
Two safe options:

Check your own email spam/junk folder — most people have real phishing emails sitting there already
Use a public sample repository like PhishTank (https://www.phishtank.com) for verified, defanged samples

Never click links or open attachments in these emails — you're only analyzing headers and metadata.
Step 2: Extract the full header
In Gmail: open the email → three dots menu → Show original. Copy the full raw header block.
Step 3: Analyze the header
Paste it into MXToolbox Header Analyzer (https://mxtoolbox.com/EmailHeaders.aspx) or do it manually — look for:

Field
What to check
Return-Path / From
Does the actual sending address match the displayed name?
Received-SPF
Pass / Fail / Softfail — did the sender's domain authorize this server to send?
DKIM-Signature
Present and valid, or missing/broken?
Authentication-Results
Combined SPF/DKIM/DMARC verdict from the receiving server
Received chain
Trace the hops — does the originating IP match the claimed sender's country/organization?

Step 4: Check URLs and attachments (without clicking)
Copy any URL from the email body and paste it into urlscan.io — it renders the page safely in a sandbox and shows you the real destination, redirects, and any malicious indicators
If there's an attachment, get its hash (sha256sum file.pdf) and check it against VirusTotal without uploading the file itself if you're not sure it's safe to upload
Step 5: Write up the investigation
Create a short report with:

Sender claimed vs. actual (mismatch details)
SPF/DKIM/DMARC result
Origin IP and what that tells you (geolocation, hosting provider — often a giveaway, e.g., a "bank" email originating from a residential IP range in an unrelated country)
URL/attachment verdict from urlscan.io / VirusTotal
Your conclusion: is this phishing, and what specific evidence proves it (not just "it looked suspicious")
What to push to GitHub
phishing-analysis-project/

├── README.md

├── sample_1_header_analysis.md    (redact real personal emails/names)

├── sample_2_header_analysis.md

└── screenshots/                    (urlscan.io / MXToolbox results)


Why this matters for your applications
Both of these give you a specific, defensible sentence for your CV and interviews instead of a vague claim:

"Deployed a Cowrie honeypot on a cloud VM and analyzed 6 days of real attacker traffic (400+ connection attempts), identifying common credential-stuffing patterns and documenting findings on GitHub."

"Analyzed phishing email headers using SPF/DKIM/DMARC verification and urlscan.io to trace sender spoofing and malicious redirect chains, documented as a portfolio case study."

That's concrete, verifiable (link to GitHub), and directly answers the exact gap we identified against the Natural Cycles posting — phishing investigation and network monitoring.

Once you've actually run these and have real output, send me your logs/findings and I'll help you write the GitHub README and turn it into CV bullet points with your real numbers (not made-up ones).

