# Grasp sandbox comic scripts

## Overview

Follow two changes to see what a sandbox isolates, then follow one run from the user's browser to the agent's computer.

## Why use a sandbox?

**Introduction**

A coding agent makes real changes. It writes files, installs dependencies, and runs commands. Grasp gives each independent run its own sandbox, with a working copy of the project and its own processes. Two tasks can try different changes to the same source code. Tests within a run see the files that run just changed.

**Panel 1 · DeepSeek**

“You add export. I’ll add filters. What if one of us deletes the wrong file?”

**Panel 2 · Claude**

“I deleted the export copy. Yours is still here! Each sandbox has its own workspace.”

**Panel 3 · Claude**

“I’ll undo that in my copy, run the tests, then send you the change to review.”

**External access**

The sandbox isolates local files and processes. If a task receives credentials that can push to Git or write to a database, it can still change those external resources.

**References** [How Grasp manages sandbox lifecycles](/help/sandbox-lifecycle/)

## What is an E2B sandbox?

**Introduction**

E2B is a service that gives AI agents isolated places to run code. Each E2B sandbox is a Linux microVM started on demand, with its own kernel and filesystem. When you select E2B, the Grasp gateway starts one from a template. The agent edits files, runs commands, and tests the project there. You see the results in your browser.

**Panel 1 · DeepSeek**

“I clicked Run in my browser. What does E2B start for this task?”

**Panel 2 · Claude**

“A separate Linux VM! The template supplies my tools. I edit the code and run tests here.”

**Panel 3 · DeepSeek**

“The app runs there. I click Export in my own browser and get the two rows I expected.”

**Pause and resume**

Grasp can be configured to pause idle E2B sandboxes. A native pause preserves the filesystem and process memory. Work can continue after resume, and network connections need to be established again.

**References** [E2B's guide to sandboxes and templates](https://docs.e2b.dev/) · [Deploy E2B with Grasp](/help/deploy-e2b/)
