# Caller ID simulator

A Flask and SQLite prototype for studying impersonation scams. A threatening call to my family prompted a question. How can an interface show that a number appears in a directory without implying that the speaker is trustworthy?

**Demo only.** All categories are examples. This project has no government affiliation, live telephone integration or official verification service. A displayed number can be spoofed.

## Run locally

Use Python 3.12 in a virtual environment.

~~~sh
python -m pip install -r requirements.txt
python -m unittest -v test_app
python app.py
~~~

Open [the dashboard](http://127.0.0.1:5000) and select a simulated call. Compare the directory example with [an unknown number](http://127.0.0.1:5000/incoming/0000000000). Use synthetic inputs only.

## What the demo stores

| Route | Behaviour |
| --- | --- |
| GET /api/caller/0000000000 | Looks up a ten-digit number without saving a call |
| GET /incoming/0000000000 | Simulates a call and retains the latest five entries in SQLite |
| GET /api/recent-calls | Returns the shared demo history |
| GET /manage-numbers | Lists directory examples in read-only mode |

The lookup accepts a +91 prefix and common separators. The directory cannot be edited over HTTP. Report buttons simulate UI feedback only. History is shared by anyone with access to the server, so keep it on localhost.

## Validation

[Regression tests](test_app.py) use temporary databases to check number formats, match labels, disabled writes, history retention and response privacy headers. The [application](app.py) supports CALLER_DEMO_DB for a separate local database path.
