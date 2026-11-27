"""Put the horror sound effects into the Clancy scripts and turn the music off.
Adds a  [sfx] name  line just above the narrator lines listed below. Safe to run twice."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUES = [
    ("At nine minutes past six, a man calls his wife", "phone_ring"),
    ("She doesn't answer.", "clock_tick"),
    ("And the house, a house with three small children", "house_night"),
    ("Within minutes, that silence would become", "hit"),
    ("Three and a half years later, a jury heard", "courtroom"),
    ("Eleven of them believed the mother", "hit"),
    ("So was it an illness, or was it a plan?", "rumble"),
    ("Lindsay Clancy was a labor and delivery nurse", "hospital_monitor"),
    ("Callan was born in May 2022.", "heartbeat@2"),
    ("After Callan, it got much worse.", "clock_tick"),
    ("Over the next four months, the trial heard", "pills"),
    ("In mid-November, after two nights with no sleep", "hospital_monitor"),
    ("Three days later, she wrote in her diary", "underwater"),
    ("In December, she told her providers", "phone_dial"),
    ("On New Year's Day, Lindsay checked herself into McLean", "door_heavy"),
    ("The next day, everything ended.", "hit"),
    ("At two minutes past four, her phone searched", "phone_typing"),
    ("At four forty seven, she called a pharmacy", "phone_dial"),
    ("And at a quarter past five, at her request, Patrick drove off", "car_leave"),
    ("In the time he was gone, prosecutors say", "footsteps_stairs"),
    ("All three were strangled", "heartbeat"),
    ("Then she cut her wrists and neck", "window_wind"),
    ("Patrick got home around six.", "car_arrive"),
    ("The bedroom door was locked.", "door_handle"),
    ("At eleven minutes past six, he called nine one one.", "phone_dial"),
    ("On the recording, he goes down, calls out", "hit@2.2"),
    ("Cora, who was five, and Dawson, who was three", "sirens"),
    ("Baby Callan was flown to Boston Children's Hospital", "helicopter"),
    ("She said that late that afternoon, she heard a man's voice.", "whisper@1"),
    ("It told her to kill the kids", "rumble"),
    ("She was charged with three counts of murder", "hospital_monitor"),
    ("The trial began in Plymouth", "courtroom"),
    ("It was almost like she was a puppet", "hit_soft"),
    ("She had to choose where, the prosecutor told the jury.", "heartbeat"),
    ("The jurors were even taken to the house in Duxbury", "footsteps_hall"),
    ("The judge ordered them to keep trying. Then a note came out.", "paper@2"),
    ("On September fourth, after about thirty eight hours", "gavel@2.5"),
    ("Outside the courthouse, hundreds of supporters", "crowd_vigil"),
]


def fix(path):
    if not os.path.exists(path):
        return
    raw = open(path, "rb").read().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(nl)
    out, n = [], 0
    for i, ln in enumerate(lines):
        if ln.startswith("MUSIC:"):
            ln = "MUSIC: off"
        body = ln.split("):", 1)[1].strip() if ln.startswith("NARRATOR") and "):" in ln else None
        if body is not None:
            for start, snd in CUES:
                if body.startswith(start) and not (out and out[-1].startswith("[sfx]")):
                    out.append("[sfx] " + snd)
                    n += 1
                    break
        out.append(ln)
    open(path, "wb").write(nl.join(out).encode("utf-8"))
    print(os.path.basename(path), ":", n, "sounds added, music off")


for p in ("scripts/clancy.txt", "scripts/clancy_test.txt"):
    fix(os.path.join(ROOT, p))
