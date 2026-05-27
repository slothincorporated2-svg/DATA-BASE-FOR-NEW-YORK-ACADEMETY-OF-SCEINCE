# GitHub Codespaces ♥️ Jupyter Notebooks

Welcome to your shiny new codespace! We've got everything fired up and running for you to explore Python and Jupyter notebooks.

You've got a blank canvas to work on from a git perspective as well. There's a single initial commit with what you're seeing right now - where you go from here is up to you!

Everything you do here is contained within this one codespace. There is no repository on GitHub yet. If and when you’re ready you can click "Publish Branch" and we’ll create your repository and push up your project. If you were just exploring then and have no further need for this code then you can simply delete your codespace and it's gone forever.

---

## BeaconSAR web app (added)

This workspace now contains a small Flask web app to record the Human Centered AI Project of Distinction email, links and photos for the BeaconSAR team.

Credentials

- Username: BEACON SAR
- Password: 123456

Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Visit http://127.0.0.1:5000 and sign in.

Uploaded photos are stored in `instance/uploads`. The database file is `instance/beaconsar.db`.

