Project Challenge competition for the module "Foundamentals of AI & Knowledge Representation" of my MSc Artificial Intelligence at University of Bologna.
NAO Planning Challenge 2026/27 - team CyberDance
Fundamentals of AI and Knowledge Representation, University of Bologna


Author: 
Limbada Yahya   -   mohmedyahya.limbada2@studio.unibo.it


REQUIREMENTS
------------
- Choregraphe 2.8 
- Python 2.7 with the NAOqi Python SDK
- Python 3.7 or newer with numpy, to run algorithm A

SETUP
-----
Run every command from the project folder.

**1. Python 3 venv for the planner**

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-planner.txt
```

If `python3 -m venv` fails on Ubuntu, install the venv module and run the two commands again:

```bash
sudo apt install python3-venv
```

**Shortcut:** `make venv` does steps 1 and 2, reading `CHOREGRAPHE_HOME` from `.env`:

```bash
cp .env.example .env
make venv
```

RUN THE CHOREOGRAPHY ON THE SIMULATED NAO
-----------------------------------------
`make run` first runs algorithm A (the A* search). The music is played with `ffplay`, from ffmpeg:

```bash
sudo apt install ffmpeg
```

**Choregraphe's virtual robot** 

```bash
ss -ltnp | grep naoqi-bin
```

Set `PORT` to that port and run the whole choreography with the music:

```bash
PORT=<port>
.venv/bin/python2 positions/14-StandInit.py 127.0.0.1 $PORT
ffplay -nodisp -autoexit -loglevel error -t 112 -af "afade=t=out:st=109:d=3" Music_demo.mp3 & make run NAO_PORT=$PORT
```

