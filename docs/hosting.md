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
response. The app accepts upload requests up to 50 MiB and audio up to 5 minutes.
An isolated worker is killed after 10 minutes, including decoder subprocesses.
The existing 50-minute Modal function timeout is an outer platform limit, not
the analysis allowance. Keep the existing single-process deployment: the busy
lock is process-local. See the [Phase 0 cost measurement procedure](phase0.md#modal-cost-measurement).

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
