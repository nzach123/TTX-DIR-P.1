# Initial Concept
c:\00_Repos\Python\TTX-DIR-P.1\docs\plan\implementation_plan.md, c:\00_Repos\Python\TTX-DIR-P.1\docs\plan\task.md

---

# Product Guide

## Overview
TTX-DIR is an AI-driven simulator designed for emergency management tabletop exercises (TTX). It leverages the power of generative AI (Google Gemini) to transform free-form player inputs into structured Incident Command System (ICS) actions and generate realistic, dynamic narrative consequences based on a Master Scenario Events List (MSEL).

## Core Vision
To provide a low-friction, high-fidelity training environment for emergency managers, allowing them to practice decision-making in high-pressure scenarios without the overhead of a full exercise staff.

## Key Features
- **Dual-Pass AI Architecture:** 
    - *Pass 1 (Extraction):* Gemini extracts structured ICS actions from free-form player input.
    - *Pass 2 (Narrative):* Gemini generates dynamic consequences based on player actions and the current MSEL inject.
- **Turn-Based MSEL Engine:** A 4-turn scenario driven by a predefined Master Scenario Events List.
- **Dynamic Infrastructure Tracking:** Tracks the state of critical infrastructure (power, water, fuel, etc.) throughout the exercise.
- **Automated After Action Report (AAR):** An AI-generated "Hot Wash" report evaluating performance in Command & Control, Resource Management, and Public Information.
- **Multi-Interface Support:** Includes both a Command Line Interface (CLI) for rapid testing and a FastAPI server for integration with external frontends (e.g., Godot).
- **Core TTX Engine:** A foundational simulation engine managing turn progression, dual-pass AI orchestration, and state persistence.

## Target Audience
- Emergency Management Professionals
- Public Safety Organizations
- Training Coordinators

## Goals
- Enhance decision-making skills through realistic simulation.
- Provide immediate, structured feedback via automated evaluation.
- Enable scalable and repeatable training scenarios.
