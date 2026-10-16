# Hosting Sonic Microscopy

The app needs a Linux server with several GB of RAM to run BEATs, EfficientAT,
and CLAP together. Hosting the HTML alone does not run the analysis pipeline.
The container supports ARM64 and x86-64 CPUs and uses the existing interface and
analysis pipeline.

## Modal: access on demand

Modal runs the app with 2 CPU cores and 12 GB RAM, with at most one container.
It scales to zero when idle and starts again when you visit its HTTPS URL. Your
Mac can be off after deployment. The first visit and first analysis after an idle
period can take longer while the container starts and models load.

As checked on October 15, 2026, the Starter plan includes $30 of monthly compute
credits. In **Settings → Usage & Billing**, set the **spend limit to $0** to stop
workloads that would incur out-of-pocket charges. Keep the separate usage budget
above $0 so the free credits remain usable. Credits cover active compute, including
builds and the short idle period before scale-down; they are not unlimited usage.
The app becomes unavailable if the workspace reaches its applicable budget.

If Modal rejects deployment with "exceeded its spend limit" despite remaining
credits and a positive usage budget, resolve the discrepancy with Modal before
relying on a $0 cap. Raising the **spend limit** to $30 permits up to $30 in net
charges after credits; it does not mean a $30 free usage allowance.

1. Create a [Modal account](https://modal.com/signup) and set those billing limits.
2. In [Secrets](https://modal.com/secrets), create a **Custom** Secret named
   `sonic-microscopy-login` in the **main** environment. Add `APP_USERNAME` and
   `APP_PASSWORD`, choosing your own username and strong password. Do not put
   these values in source files or share them in chat.
3. From this project directory, install the deployment client and authenticate
   using the project's virtual environment (created in the README's Setup):

   ```bash
   .venv/bin/python -m pip install -r requirements-deploy.txt
   .venv/bin/python -m modal setup
   ```

   If the environment does not have pip, use
   `uv pip install --python .venv/bin/python -r requirements-deploy.txt`.

4. For a new Secret, generate its session signing key once. This adds
   `APP_SESSION_SECRET` without reading or changing your login credentials:

   ```bash
   .venv/bin/python -c 'import modal, secrets; modal.Secret.from_name("sonic-microscopy-login", environment_name="main").update({"APP_SESSION_SECRET": secrets.token_urlsafe(32)})'
   ```

   Skip this when using an existing Secret that already has `APP_SESSION_SECRET`.
   Running it again rotates the key and invalidates remembered logins after
   redeployment.

5. Deploy the app:

   ```bash
   .venv/bin/python -m modal deploy --env main modal_app.py
   ```

6. Open the HTTPS URL printed for `web` and enter the app credentials when your
   browser prompts. Bookmark this URL. The deployment stays available without
   leaving the deployment command or your Mac running.

Successful login sets a signed, HTTPS-only, HttpOnly cookie valid for 30 days in
that browser. It survives browser restarts and container scale-down. Clearing
cookies, switching browsers, or changing the username, password, or session key
requires a fresh login. Browser-cached credentials may log you in automatically.

The last completed report and its audio are saved together in browser IndexedDB
and restored when you reopen this same URL in the same browser profile, including
section playback. This survives Modal container scale-down and redeployment at
that URL without a Modal Volume or server database. It does not sync across
devices or browsers. Clearing site data or browser storage eviction removes the
saved analysis; private browsing may discard it when closed. If storage is full
or unavailable, the current report still works and shows a notice. Anyone using
the same browser profile can view its saved report and audio after accessing the app.

The initial build downloads the public model weights into the image. Local audio,
reports, credentials, and model caches are excluded from the uploaded build
context. Modal injects the login Secret only at runtime. Both the page and analysis
endpoint require login. One analysis runs at a time; another receives a busy
response. Browser requests can follow Modal's redirects for analyses lasting up
to about 50 minutes.

The app removes its temporary audio file after processing. Uploaded audio and
reports pass through Modal; review its [security and privacy documentation](https://modal.com/docs/guide/security)
before using confidential recordings. Export any reports you want to keep.

To update the app, run the same deploy command again. To stop the deployment,
open **Apps → sonic-microscopy** in the Modal dashboard and choose **Stop**.
Changing a Secret requires redeploying to apply it to new containers.

Sources: [pricing](https://modal.com/pricing),
[budgets and spend limits](https://modal.com/docs/guide/budgets),
[deployment lifecycle](https://modal.com/docs/guide/apps),
[Secrets](https://modal.com/docs/guide/secrets),
[HTTP request timeouts](https://modal.com/docs/guide/webhook-timeouts).

## Oracle Always Free

As checked on October 15, 2026, Oracle documents an Always Free allowance of
1,500 Ampere A1 OCPU hours and 9,000 GB memory hours per month. One
`VM.Standard.A1.Flex` VM with **2 OCPUs and 12 GB RAM** fits a full 31-day month
(1,488 OCPU hours and 8,928 GB memory hours). These are allocated VM hours;
they count while the VM runs, including when nobody is using the app. The
allowance is shared across your A1 resources. A default 50 GB boot disk fits the
200 GB combined Always Free boot/block storage allowance if it is your only disk.

Create the VM in your account's home region using **Ubuntu 24.04 ARM64** and
save its SSH private key locally. Select Always Free eligible resources and keep
the account on the free plan. The temporary trial credit is separate from Always
Free. Oracle says your card is not charged unless you upgrade your account.

Free capacity may be unavailable, Always Free has no uptime SLA, and Oracle may
reclaim idle VMs based on utilization over seven days. This is a material limit
for an occasionally used personal app; automatic restarts cannot prevent it.
Oracle's FAQ also says accounts idle for 30 days or more may be suspended or
terminated. Not using the app every day does not itself trigger a charge.
Do not select larger paid resources to work around a capacity shortage.

Sources: [Always Free resources and reclamation](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm),
[Free Tier FAQ](https://www.oracle.com/cloud/free/faq/).

### Install and start

Connect from your Mac, replacing the placeholders with your actual key and IP:

```bash
chmod 600 /path/to/ssh-key.key
ssh -i /path/to/ssh-key.key ubuntu@SERVER_PUBLIC_IP
```

On the Ubuntu VM, install Docker Engine and its Compose plugin using
[Docker's official Ubuntu instructions](https://docs.docker.com/engine/install/ubuntu/#install-using-the-repository).
Then copy this project's current source to the VM. For a public repository with
the deployment changes already pushed, you can use:

```bash
sudo apt-get update
sudo apt-get install -y git
git clone https://github.com/leonidasiy/music-analysis.git
cd music-analysis
sudo docker compose up -d --build
```

The initial build downloads Python packages and several GB of public model
weights, verifies the BEATs checkpoint, and loads all three models to catch setup
errors. It takes time; the app starts only after the build succeeds. The build
context excludes local audio, reports, credentials, environments, and caches.
The image runs as an unprivileged user.

Verify on the VM:

```bash
curl --fail http://127.0.0.1:8000/ --output /dev/null
sudo docker compose logs --tail=50 app
```

The app uses Gunicorn with one process and two threads, preserving the existing
one-analysis-at-a-time lock. CPU analysis of long songs can take several minutes;
the deployment does not impose a request timeout. First use still loads models
into memory and computes the CLAP text cache. Uploaded files are temporary and
are removed after success or failure. Reports are returned to your browser.

### Remote access

Compose binds the app to the VM's loopback address. You must set up either
private access or an authenticated HTTPS reverse proxy before remote use. The
app itself has no login. Exposing port 8000 publicly would let anyone use the
analysis server.

For private personal access, [Tailscale Serve](https://tailscale.com/docs/features/tailscale-serve)
can provide an HTTPS address available to your signed-in devices. Install
Tailscale on the VM and each device you want to use, sign them into your own
network, and enable HTTPS when prompted. On the VM:

```bash
sudo tailscale serve --bg http://127.0.0.1:8000
```

Use the HTTPS URL printed by that command while Tailscale is connected on your
device. Serve keeps the address private to your Tailscale network; use Serve
rather than the publicly exposed Funnel feature. Personal use has a free plan;
check [current plan eligibility and limits](https://tailscale.com/pricing).

Your Mac can be off: Docker and Tailscale run on the cloud VM. The cloud server
must still be running and available. Keep inbound port 8000 closed in Oracle's
network rules. If you prefer a public URL, configure a domain, HTTPS, and
authentication in a reverse proxy first.

### Operations

```bash
sudo docker compose logs -f app       # error and startup logs
sudo docker compose restart app      # restart after a problem
sudo docker compose down             # stop the app; the VM still consumes hours
sudo docker compose up -d --build    # rebuild after copying source updates
```

The restart policy starts the app after crashes and VM reboots, provided Docker
starts at boot. Models are stored inside the image; deleting the VM removes its
copy. Keep source code in Git and export reports you want to keep. Recreating a
container may recompute the small CLAP text cache.
