# The Soup Store PostHog UX Analytics Midterm
**CSI 3210 - Oakland University**

The Soup Store is an e-commerce web application built with Python and Flask. The app features a full 5-step purchasing funnel integrated with **PostHog** product analytics to capture real-time user behavior, identity mapping, and conversion funnel data.

## Overview and Objectives
* **Problem Statement:** Online specialty food retailers face high cart abandonment rates but often lack real-time visibility into where users drop off during checkout.
* **Target User:** Busy, convenience-oriented gourmet shoppers looking for fresh meal options with zero checkout friction.
* **Core Goal:** Build a seamless e-commerce ordering flow while tracking user activity via PostHog event analytics to analyze funnel conversion.

## Tech Stack and Frameworks
* **Backend Framework:** Python 3.10 / Flask 3.0+
* **Product Analytics:** PostHog Python SDK
* **Frontend:** HTML5, Modern Responsive CSS3
* **Environment Management:** Conda / Pip

## Prerequisites

Ensure you have Conda installed on your system before setting up the project.

### Environment Setup
* **Change directory to correct location:
	```bash
		cd <your-path-prefix-here>/GitHub/css-for-ui-ux
	```
	
* **Create a Conda environment using Python 3.10:


   ```bash
   conda create --name csi3210 python=3.10 -y
   ```

* **Activate the environment:

   ```bash
   conda activate csi3210
   ```
* **Install needed dependencies:
	```bash
	cd app_midterm
	python -m pip install -r requirements.txt
	```
### How to Run

* **Within the same directory as above, simply run:
	```bash
	python app.py
	```
Then open the stated localhost in your browser.

## Repository Sanitization Note (via agy)
This private `ui-ux-final` repository was created from `css-for-ui-ux` via agy (Antigravity) with full branch/commit history preserved and API tokens/keys (`POSTHOG_API_KEY` values in `config.py`, `.swp` swap files, and `config` `.pyc` bytecode) scrubbed across all commits.
