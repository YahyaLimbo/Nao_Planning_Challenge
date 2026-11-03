NAO Planning Challenge 2026/27 - team CyberDance
Choreography: "Reboot"
Fundamentals of AI and Knowledge Representation, University of Bologna


TEAM
----
[Name Surname]  -  [email]
[Name Surname]  -  [email]


REPOSITORY
----------
[repository link]


WHAT IT IS
----------
"Reboot" is a two-act dance-theatre piece for NAO, 1:49 long.

  Act 1, Boot (0:00-0:53): the robot crashes, goes offline and reboots,
  mimed through the mandatory postures.
  Act 2, Human (0:53-1:49): "hello, world". It dances its factory program,
  copies a human party dance and human tiredness, glances offstage, bows
  and powers down.

Algorithm A (src/planner/plan.py) plans the sequence with A* search from the
AIMA library. The story fixes the order of the mandatory positions; A* fills
every gap between two consecutive mandatory positions with the fastest legal
bridge that uses the intermediate moves the story asks for.


REQUIREMENTS
------------
- Choregraphe 2.8 with its virtual robot (developed and timed on 2.8.8,
  robot model NAO H25).
- Python 2.7 with the NAOqi Python SDK (naoqi, qi), to run the positions.
  Choregraphe for Linux already ships one in <Choregraphe>/bin/python2;
  on the NaoUbuntu VM the system python2.7 with NAOqi works too.
- Python 3.7 or newer with numpy, to run algorithm A. The AIMA files it
  needs (search.py, utils.py) are included in src/aima.
- bash and GNU make (optional: every make target is a one-line command,
  given below).


SETUP
-----
1. Optional, only if no python2.7 with NAOqi is on the PATH:
       cp .env.example .env
   and set CHOREGRAPHE_HOME to the extracted Choregraphe folder.
   Any other Python 2.7 that has NAOqi can be given with
       PY2_NAOQI=/path/to/python2.7 make venv

2. Create the environment:
       make venv
   This builds .venv (Python 3 + numpy for the planner) and links
   .venv/bin/python2 to the Python 2.7 that can import naoqi.
   Without make:
       python3 -m venv .venv
       .venv/bin/pip install -r requirements-planner.txt
       ln -s /path/to/python2.7-with-naoqi .venv/bin/python2


RUN ALGORITHM A
---------------
       make generate
   or
       PYTHONPATH=src .venv/bin/python -m planner.plan -o choreography/out/plan.json

It prints the search of every gap, the plan with the cost of each step, the
total time and a check of every constraint, then writes
choreography/out/plan.json.

Other commands:
       make validate PLAN=choreography/out/plan.json   check a plan
       make compare        BFS, DFS, uniform cost and A* on the same gaps
       make dry-run        walk the plan without a robot


RUN THE CHOREOGRAPHY ON THE SIMULATED NAO
-----------------------------------------
A. Choregraphe's own virtual robot (for example on the NaoUbuntu VM)
   1. Open Choregraphe and connect to the virtual robot.
   2. Find its port: Choregraphe shows the address of the virtual robot in
      Connection > Connect to... ; on Linux you can also run
          ss -ltnp | grep naoqi-bin
   3. Run the plan:
          make run NAO_PORT=<port>
      or
          .venv/bin/python2 src/executor/run_choreography.py choreography/out/plan.json --ip 127.0.0.1 --port <port>

B. Headless NAOqi from the Linux Choregraphe (how we developed and timed it)
   1. make robot          (needs CHOREGRAPHE_HOME in .env)
   2. Open Choregraphe and connect it to 127.0.0.1:9559 to watch the robot.
   3. make run

run_choreography.py prints the time of every step; --timings FILE saves them.


MUSIC
-----
The track is not in the repository: [song title, artist, link].
Music cannot play on a simulated robot, so start the track and make run at
the same moment. Cues: Hello enters at 0:53 during the build-up where the
kick drops out, and the drop lands on the Macarena at 1:05. The show ends at
1:49 in Crouch while the music fades.


THE CHOREOGRAPHY
----------------
Times measured on the simulated NAO (the planner predicts 107.6 s).

   #  position             start   length
   1  StandInit            0:00.0    1.2 s   initial position
   2  Sit                  0:01.2   17.6 s   mandatory
   3  SitRelax             0:18.8    7.6 s   mandatory
   4  StandZero            0:26.4   15.1 s   mandatory
   5  Stand                0:41.5    2.2 s   mandatory
   6  Rotation_foot_RLeg   0:43.7    9.3 s   intermediate
   7  Hello                0:53.0    4.7 s   mandatory
   8  Robot_dance          0:57.7    8.3 s   intermediate, ours
   9  Macarena             1:06.0   10.9 s   intermediate, ours
  10  Wipe_Forehead        1:16.9    4.9 s   mandatory
  11  Rotation_foot_LLeg   1:21.8    9.6 s   intermediate
  12  Turn_back            1:31.4    9.1 s   intermediate, ours
  13  Bow                  1:40.5    5.3 s   intermediate, ours
  14  Crouch               1:45.8    3.1 s   goal position
                                    -------
                       total       108.8 s   (limit 120 s)

6 mandatory positions, 6 distinct intermediate positions (minimum 5).


ALGORITHM A IN SHORT
--------------------
- Each gap between two mandatory positions is an AIMA Problem (GapProblem).
  State: (current position, intermediates used in the gap, index of the next
  required move).
- Actions: any runnable position whose start posture matches the end posture
  of the current one; required moves only in story order; free moves only
  while the gap's quota has room; an intermediate is never repeated.
- Heading: Rotation_foot_LLeg turns the robot +90 degrees and Turn_back -90.
  The robot never turns its back to the audience, and every mandatory
  position, the start and the goal are performed facing front.
- Cost: measured seconds, depending on the previous position
  (choreography/transitions.json, with per-position values in
  choreography/positions.json).
- Heuristic: the cheapest possible cost of every required move still
  missing, plus the cheapest free moves still needed, plus the target. It
  never overestimates, so A* returns the fastest legal bridge.
- src/planner/astar_reference.py is a global A* over the whole problem, used
  to check that the per-gap search reaches the same optimum when given the
  same order and quotas.


PROJECT LAYOUT
--------------
  choreography/positions.json    catalogue: positions, postures, durations
  choreography/transitions.json  measured transition times
  positions/                     position scripts (Python 2.7 + NAOqi)
  src/planner/                   algorithm A, catalogue, comparison tools
  src/aima/                      search.py and utils.py from aima-python
  src/executor/                  runs a plan on the robot
  scripts/                       venv setup, headless robot
  Makefile


CREDITS
-------
- Positions 1-17 and the .crg files come from the course repository
  https://github.com/ProjectsAI/NAO_Planning_Challenge . We removed their
  Italian text-to-speech lines and changed the posture speeds.
- Positions 18-23 (Hello, Wipe_Forehead, Robot_dance, Macarena, Turn_back,
  Bow) are ours. Robot_dance is inspired by a Cyberpunk 2077 clip, Macarena
  by a YouTube Short.
- src/aima: aima-python (https://github.com/aimacode/aima-python), MIT
  licence, see src/aima/LICENSE.
- src/planner/reporting.py is adapted from the reporting.py of the course's
  search lab.
