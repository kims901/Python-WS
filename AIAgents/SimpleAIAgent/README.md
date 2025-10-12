SimpleAIAgent
================

Setup
-----

1. Copy `.env.example` to `.env` and set your OpenAI key:

	OPENAI_API_KEY=sk-...your key...

2. (Optional) Install recommended packages if you haven't already:

	- langchain
	- python-dotenv (optional, for loading .env automatically)

	You can install them with pip:

	pip install langchain python-dotenv

Running
-------

Run the main script:

```bash
/usr/local/bin/python3 main.py
```

The program will read `OPENAI_API_KEY` from your environment. If it's missing, it will exit with an instructive message.

Security
--------

Do not commit `.env` into version control. The repo already contains `.gitignore` with `.env` listed.
