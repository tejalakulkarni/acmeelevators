# acmeelevators
Building AI based elevators

This is a toy project. The goal of this project is to learn AI based SDLC.


# For setting up python repo, run the following
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pyrefly init

# For running checks, run
black .
pylint src tests
pyrefly check
pytest