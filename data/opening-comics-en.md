# Grasp Sandbox Comics

## Overview

Follow DeepSeek Whale and Lady Claude as they add an export button to an orders page. See where the agent works, what a mistake can affect, and how you can verify the result.

## Why use a sandbox?

**Introduction**

To make a change, an agent needs to read and write files, install dependencies, and run commands. A sandbox gives each run its own environment, so those actions first affect that run's project copy and processes. Two runs can start with the same repository and work separately. Within a single run, implementation and testing share the same workspace.

**Panel 1 · DeepSeek Whale**

“I'm adding an export button, and my teammate is changing the filters on the same orders page. If I edit the wrong file, will it change their copy?”

**Panel 2 · Lady Claude**

“With separate runs for the export and filter changes, Grasp gives each its own workspace. If I accidentally delete a file here, the other copy is still there.”

**Panel 3 · Lady Claude**

“The updated files are right here on this desk, and the tests use that same code. I'll filter for orders awaiting shipment and open the CSV to see if it includes anything else.”

**External access**

A sandbox isolates the execution environment. Pushing to Git and writing to a database still depend on the permissions granted by those services. When separate changes land on the same branch, check for merge conflicts.

## What is an E2B sandbox?

**Introduction**

E2B provides isolated Linux microVMs on demand. Think of one as a small computer dedicated to a task. When you choose E2B, Grasp asks the gateway to start a machine from a template with common tools. The agent checks out code, edits files, and runs tests there. You can follow along, open a preview, and verify the result in Grasp.

**Panel 1 · DeepSeek Whale**

“Grasp has handed off the export task. Which computer actually runs the code?”

**Panel 2 · Lady Claude**

“With E2B, Grasp starts a small, isolated computer from a template. I'll check out the project, install the dependencies, and test the export there.”

**Panel 3 · DeepSeek Whale**

“The app runs on that little computer. I open the Grasp preview in my own browser, click Export, and check which orders are in the CSV.”

**Pause and resume**

Grasp can save an idle E2B sandbox's state and pause it to free compute resources, depending on your settings. When the sandbox resumes, it can pick up from the saved files and processes. External network connections need to be reestablished.
