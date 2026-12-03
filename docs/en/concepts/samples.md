# Grasp concept comics · Three review scripts

## Why use a sandbox?

A coding agent makes real changes. It writes files, installs dependencies, and runs commands. Grasp gives each independent run its own sandbox, with a working copy of the project and its own processes. Two tasks can try different changes to the same source code. Tests within a run see the files that run just changed.

### Panel 1

DeepSeek and Claude each receive a working copy of the same project.

> You add export. I’ll add filters. What if one of us deletes the wrong file?

### Panel 2

Claude deletes the wrong file at her desk. DeepSeek holds up her intact copy.

> I deleted the export copy. Yours is still here! Each sandbox has its own workspace.

### Panel 3

Claude restores the file at the same workbench and her test passes.

> I’ll undo that in my copy, run the tests, then send you the change to review.

The sandbox isolates local files and processes. If a task receives credentials that can push to Git or write to a database, it can still change those external resources.

[How Grasp manages sandbox lifecycles](https://cocofhu.github.io/grasp-site/en/help/sandbox-lifecycle/)

[Read the comic](https://cocofhu.github.io/grasp-site/en/concepts/q-why-sandbox/) · [Open the lettered image](https://cocofhu.github.io/grasp-site/assets/concepts/en/q-why-sandbox.png)

## What is an E2B sandbox?

E2B is a service that gives AI agents isolated places to run code. Each E2B sandbox is a Linux microVM started on demand, with its own kernel and filesystem. When you select E2B, the Grasp gateway starts one from a template. The agent edits files, runs commands, and tests the project there. You see the results in your browser.

### Panel 1

DeepSeek starts the task from her laptop.

> I clicked Run in my browser. What does E2B start for this task?

### Panel 2

Beside the template, Claude uses a terminal to work on project files inside a separate virtual machine.

> A separate Linux VM! The template supplies my tools. I edit the code and run tests here.

### Panel 3

DeepSeek exports two order rows in her browser while the application keeps running remotely.

> The app runs there. I click Export in my own browser and get the two rows I expected.

Grasp can be configured to pause idle E2B sandboxes. A native pause preserves the filesystem and process memory. Work can continue after resume, and network connections need to be established again.

[E2B's guide to sandboxes and templates](https://docs.e2b.dev/) · [Deploy E2B with Grasp](https://cocofhu.github.io/grasp-site/en/help/deploy-e2b/)

[Read the comic](https://cocofhu.github.io/grasp-site/en/concepts/q-e2b-sandbox/) · [Open the lettered image](https://cocofhu.github.io/grasp-site/assets/concepts/en/q-e2b-sandbox.png)

## The sandbox is stuck on Preparing. What is it waiting for?

Note the start time in the run details and find the matching attempt in the gateway log. If you have the sandbox ID, filter by `sandbox_id`. Look for the last stage that succeeded and the first error after it. If E2B started the machine but the runtime download reports `Could not resolve host`, check the download address and whether the sandbox can resolve its hostname.

### Panel 1

Grok considers restarting at the spinning screen. Kimi points to the log for this run.

> Still preparing. Restart it?

> First, use the start time to find this attempt in the gateway log.

Example · run details

```text
Status: Preparing
Default readiness timeout: 20 minutes
```

### Panel 2

Kimi checks the instance record and points to the first error in the download log.

> The VM started. The download failed on a host lookup. Check that name first.

E2B bootstrap log · example error

```text
curl: (6) Could not resolve host: runtmie.example.test
```

### Panel 3

Grok compares the logged name with the deployment configuration and spots two transposed letters.

> Found it! The download URL says runtmie instead of runtime.

Compare with the configured hostname · example

```text
runtmie.example.test → runtime.example.test
```

### Panel 4

Kimi verifies DNS inside the sandbox. Grok confirms the new run reaches Ready.

> The corrected name resolves inside the sandbox. The next run reached Ready.

Check in the sandbox · substitute your hostname

```text
getent hosts runtime.example.test
New run: Ready
```

### Other startup errors

- `ImagePullBackOff`　Kubernetes has not pulled the image. Read that Pod’s events to distinguish a wrong image name, missing registry access, or a connection failure.
- `grasp-bootstrap` · `MANIFEST`　The bootstrap script received a download, but it is not the expected archive or is missing its manifest. Check what the URL returned against the runtime bundle supplied by Grasp.

For a Compose deployment, start with `docker compose logs gateway`. When E2B bootstrap exits with an error, the gateway tries to include the last 20 lines of `/run/grasp-e2b/bootstrap.log`.

[Troubleshoot Grasp by stage](https://cocofhu.github.io/grasp-site/en/help/troubleshooting/#diagnose)

[Read the comic](https://cocofhu.github.io/grasp-site/en/concepts/questions/448/) · [Open the lettered image](https://cocofhu.github.io/grasp-site/assets/concepts/en/questions/448.webp)
