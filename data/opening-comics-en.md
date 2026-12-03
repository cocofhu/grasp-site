# Grasp Sandbox Comics

## Overview

Follow DeepSeek and Claude as they add an export button to an orders page. See where the agent works, what a mistake can affect, and how you can verify the result.

## Why use a sandbox?

**Introduction**

To make a change, an agent needs to read and write files, install dependencies, and run commands. A sandbox gives each run its own environment, so those actions first affect that run's project copy and processes. Two runs can start with the same repository and work separately. Within a single run, implementation and testing share the same workspace.

**Panel 1 · DeepSeek**

“Same orders page. If I delete a file, will my teammate lose it too?”

**Panel 2 · Claude**

“Look! I deleted my export copy. Filters has its own run, so that copy is safe.”

**Panel 3 · Claude**

“Tests use the code I just changed. Let’s filter for unshipped orders and check the CSV.”

**External access**

A sandbox isolates the execution environment. Pushing to Git and writing to a database still depend on the permissions granted by those services. When separate changes land on the same branch, check for merge conflicts.

## What is an E2B sandbox?

**Introduction**

E2B provides isolated Linux microVMs on demand. Think of one as a small computer dedicated to a task. When you choose E2B, Grasp asks the gateway to start a machine from a template with common tools. The agent checks out code, edits files, and runs tests there. You can follow along, open a preview, and verify the result in Grasp.

**Panel 1 · DeepSeek**

“Which computer actually runs my export task?”

**Panel 2 · Claude**

“This one! Grasp starts an isolated Linux machine from an E2B template. I run my code and tests here.”

**Panel 3 · DeepSeek**

“The app runs there. I open its preview here and check which orders made it into the CSV.”

**Pause and resume**

Grasp can save an idle E2B sandbox's state and pause it to free compute resources, depending on your settings. When the sandbox resumes, it can pick up from the saved files and processes. External network connections need to be reestablished.
