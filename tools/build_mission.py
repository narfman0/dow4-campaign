#!/usr/bin/env python3
"""Compile a mission spec (missions/<id>.json, our own text and numbers) into a pack for the DoW4 Custom Maps plugin.

    build_mission.py missions/m01.json [--test win|lose] [--out DIR]

A mission is built on a shipped campaign mission (its "canvas"): map, starting bases, resource points and neutral
objects stay, all of its own scripting, objectives, timelines and dialogs go, and the spec's take their place.
The pack holds game data: local use only, never publish it. --test adds a trigger that fulfils the winning
objective (or removes the player's headquarters) after "testAt" seconds, so a run without a player reaches the end.

Spec:
  id, canvas, title, description
  keepUnits      keep the canvas's starting units: {"1": true, "2": false}
  removeActions  SUIDs of starting actions of the canvas to leave out
  resources      {"Requisition": n, ...} overrides of the starting resources
  objectives     [{id, text, level: primary|secondary, start: bool, win: bool, done: {"flag": f}|{"hqLost": slot}}]
  loseWhen       a condition as in "done" (default: player HQ lost)
  events         [{id, when, do: [...], on: bool}]
     when        {"at": s} | {"every": s} | {"groupDead": g} | {"hqLost": slot} | {"near": [x,y], "radius": r, "slot": n}
                 | {"called": true}
     do          {"say": dialog} | {"spawn": [[unit, x, y], ...], "slot": n, "group": g, "attack": [x, y]}
                 | {"order": g, "attack": [x, y]} | {"set": flag} | {"objective": id} | {"on": event} | {"off": event}
                 | {"call": event} | {"message": text, "seconds": s} | {"ping": [x, y]} | {"ai": bool, "slot": n}
                 | {"end": "win"|"lose"} | {"camera": "home"} | {"killAll": "structures"|"units", "slot": n}
  dialogs        {id: {lines: [[speaker, text, seconds], ...], cutscene: bool, camera: [[x, y, zoom, seconds], ...]}}
"""
import argparse
import copy
import json
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DUMP = ROOT.parent / "dow4-mods" / "dumps" / "build-27447005"
BP = "KingArt.BattleLib.BattlePlan."
LIB = ", KingArt.BattleLib.Public"


class SpecError(Exception):
    pass


def world(p):
    return {"$type": BP + "WorldScriptingPosition" + LIB, "Position": {"X": float(p[0]), "Y": float(p[1])}}


class Mission:
    def __init__(self, spec):
        self.s = spec
        self.next = 1_000_000  # far above every id of the canvas
        self.texts, self.dialogs, self.timelines = {}, {}, {}
        c = spec["canvas"]
        self.scenario, self.field, self.plan = (json.loads((DUMP / k / f"{c}.json").read_text())
                                                for k in ("scenarios", "battlefields", "battleplans"))
        self.data = self.plan["Data"]
        self.groups = {}
        self.flags = {}
        self.events = {e["id"]: self.id() for e in spec["events"]}
        if len(self.events) != len(spec["events"]):
            raise SpecError("two events share an id")
        self.objectives = {o["id"]: self.id() for o in spec["objectives"]}
        self.dialog_ids = {d: self.id() for d in spec.get("dialogs", {})}

    def id(self):
        self.next += 1
        return self.next

    def key(self, *parts):
        return "_".join([self.s["id"].lower(), *parts])

    def make(self, kind, **fields):
        return {"$type": BP + kind + LIB, "SUID": self.id(), "Enabled": True, **fields}

    def look(self, table, name, what):
        if name not in table:
            raise SpecError(f"unknown {what} '{name}' (known: {', '.join(map(str, table))})")
        return table[name]

    def group(self, name):
        if name not in self.groups:
            self.groups[name] = {"SUID": self.id(), "Identifier": name, "Members": [], "IsInternal": False}
        return self.groups[name]

    def flag(self, name):
        if name not in self.flags:
            self.flags[name] = self.id()
        return self.flags[name]

    # ---- conditions
    def condition(self, c):
        kind = BP + "%s" + LIB
        base = {"SUID": self.id(), "Description": "", "InvertCondition": False, "Enabled": True}
        if "flag" in c:
            empty = {"$type": kind % "DistanceComparisonData",
                     "TargetA": {"Source": 0, "Position": {"X": 0.0, "Y": 0.0}, "TargetSUID": -1, "PositionMethod": 0},
                     "TargetB": {"Source": 0, "Position": {"X": 0.0, "Y": 0.0}, "TargetSUID": -1, "PositionMethod": 0}}
            return {"$type": kind % "CompareScriptingConditionConfig", **base, "Identifier": "Compare",
                    "Data": {"DataA": empty, "Comparison": 0, "DataB": copy.deepcopy(empty)},
                    "ValueA": {"$type": kind % "BoolGlobalVariableSValue", "VariableSUID": self.flag(c["flag"])},
                    "Comparison": 0, "ValueB": {"$type": kind % "ExplicitBoolSValue", "Value": True}}
        if "hqLost" in c:
            return {"$type": kind % "HeadquartersLostScriptingConditionConfig", **base, "Identifier": "HeadquarterLost",
                    "BattleSlotId": c["hqLost"]}
        if "groupDead" in c:
            return {"$type": kind % "ScriptGroupEmptyScriptingConditionConfig", **base, "Identifier": "ScriptGroupEmpty",
                    "ScriptGroupSUID": self.group(c["groupDead"])["SUID"], "GroupMustExist": True}
        raise SpecError(f"unknown condition {c}")

    # ---- actions
    def spawn(self, unit, x, y, slot, group):
        a = self.make("SpawnUnitScriptingActionConfig", ScriptGroupSUIDs=[], BattleSlotId=slot, PositionType=0,
                      Position={"X": float(x), "Y": float(y)}, PositionScriptGroupSUID=-1, PositionVariableSUID=-1,
                      ScriptGroupPositionMethod=0, Direction=0.0, HasInitialTarget=False, SpawnPosition=world((x, y)),
                      TargetPosition={"X": 0.0, "Y": 0.0}, SpawnzoneSUID=-1, HasSpawnzone=False, UseFactionDeploy=False,
                      Stance={"Enabled": False, "Value": 0}, Style={"Enabled": False, "Value": 0}, HealthPercent=100,
                      Invulnerable=False, DealNoDamage=False, BehaviourSUID=-1, UnlockForAI=False, VisualBattleSlot=-100,
                      UnitIdentifier=unit, Unaware=False, EnterCover=False, VeterancyLevel=0, ModelCount=-1)
        if group:
            g = self.group(group)
            a["ScriptGroupSUIDs"] = [g["SUID"]]
            g["Members"].append(a["SUID"])
        return a

    def order(self, group, to):
        return self.make("AttackMoveToScriptingActionConfig", ScriptGroupSUID=self.group(group)["SUID"],
                         TargetData={"Source": 0, "TargetSUID": 0, "Position": {"X": 0.0, "Y": 0.0}, "PositionMethod": 0},
                         Position=world(to), ShouldCollectCollectibles=False, ShouldFocusTargetSuid=False,
                         AttackOptionsAssembler="AttackEntityAssembler")

    def actions(self, d):
        if "say" in d:
            return [self.make("StartTimelineScriptingActionConfig", TimelineSUID=self.look(self.dialog_ids, d["say"], "dialog"))]
        if "spawn" in d:
            out = [self.spawn(u, x, y, d["slot"], d.get("group")) for u, x, y in d["spawn"]]
            if "attack" in d:
                if "group" not in d:
                    raise SpecError("a spawn with \"attack\" needs a \"group\"")
                out.append(self.order(d["group"], d["attack"]))
            return out
        if "order" in d:
            return [self.order(d["order"], d["attack"])]
        if "set" in d:
            return [self.make("SetOrAdjustGlobalVariableScriptingActionConfig", VariableSUID=self.flag(d["set"]), VariableName="",
                              AdjustmentType=2, SetType=0, LocalVariableType=0, TargetVariableSUID=-1,
                              AdjustmentValue={"$type": BP + "BooleanScriptingVariableValue" + LIB, "Value": True, "Type": 0},
                              Value={"$type": BP + "ExplicitBoolSValue" + LIB, "Value": True})]
        if "objective" in d:
            return [self.make("ActivateOutcomeScriptingActionConfig",
                              OutcomeSUID=self.look(self.objectives, d["objective"], "objective"), ActivateAllSubOutcomes=True)]
        for word, kind in (("on", "ActivateTrigger"), ("off", "DeactivateTrigger"), ("call", "CallNamedTrigger")):
            if word in d:
                return [self.make(kind + "ScriptingActionConfig", TriggerSUID=self.look(self.events, d[word], "event"))]
        if "message" in d:
            key = self.key("message", str(self.next))
            self.texts[key] = d["message"]
            return [self.make("ScreenMessageScriptingActionConfig", Message=key, IsLocaKey=True, Duration=float(d.get("seconds", 6)),
                              Position={"X": 0.0, "Y": 0.0}, Color={"R": 1.0, "G": 1.0, "B": 1.0, "A": 1.0},
                              ShoutId={"Enabled": False}, BattleSlotIds=[-1, 0, 1, 2])]
        if "ai" in d:
            return [self.make(("StartAI" if d["ai"] else "StopAI") + "ScriptingActionConfig", BattleSlotId=d["slot"])]
        if "end" in d:
            return [self.make("TriggerMatchResultScriptingActionConfig", OutcomeResultType={"win": 0, "lose": 1}[d["end"]],
                              PlayEndSequence=False, EndSequencePosition=world((0, 0)))]
        if d.get("camera") == "home":
            return [self.make("ResetCameraToBattleslotScriptingActionConfig", BattleSlotId=1, Immediately=True, Duration=0.0)]
        if "killAll" in d:
            # built-in groups: 2n = all units of player n, 2n + 1 = all structures
            g = 2 * d["slot"] + (1 if d["killAll"] == "structures" else 0)
            return [self.make("RemoveEntitiesScriptingActionConfig", Source=0, ScriptGroupSUIDs=[g], RemovalType=0)]
        raise SpecError(f"unknown action {d}")

    def event(self, e):
        w = e["when"]
        t = {"Tag": 0, "Identifier": e["id"], "OneShot": "every" not in w}
        if "at" in w or "every" in w:
            kind = "TimedScriptingTriggerConfig"
            t.update(DelayInSeconds=float(w.get("at", w.get("every"))), IntervalInSeconds=float(w.get("every", 0)))
        elif "groupDead" in w or "hqLost" in w:
            kind = "EntityRemovedScriptingTriggerConfig"
            t["Condition"] = self.condition(w)
        elif w.get("called"):
            kind = "NamedScriptingTriggerConfig"
        else:
            raise SpecError(f"unknown trigger {w}")
        t["Actions"] = [a for d in e["do"] for a in self.actions(d)]
        t["ElseActions"] = []
        # "group dead" waits until the group exists: it is armed by the event that spawns the group, or by "on"
        return {"$type": BP + kind + LIB, "SUID": self.events[e["id"]], "Enabled": e.get("on", True), **t}

    # ---- dialogs: a file with the lines and a timeline that plays them
    def dialog(self, short, d):
        # the game only loads timelines named ig_* (cutscene, stops the game's HUD) or bs_* (talk during play)
        name = ("ig_" if d.get("cutscene") else "bs_") + short
        lines, segments, camera, t, el = [], {}, [], 0, 19
        for i, (speaker, text, seconds) in enumerate(d["lines"]):
            guid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{self.s['id']}/{name}/{i}"))
            key = f"dialog_{self.key(name, str(i))}"
            self.texts[key] = text
            lines.append({"Id": guid, "SpeakerKey": speaker, "DialogKey": key, "Directions": "", "SpeakerPosition": 0})
            segments.setdefault(speaker, []).append({"DisplayName": f"DialogLine{i}", "TimeStart": t, "TimeDuration": seconds,
                "Action": self.make("PlayDialogLineScriptingActionConfig", GUID=guid, DialogConfigIdentifier=name), "IsExecuted": False})
            t += seconds
        seg = lambda n, at, dur, a: {"DisplayName": n, "TimeStart": at, "TimeDuration": dur, "Action": a, "IsExecuted": False}
        fog = []
        if d.get("cutscene"):
            at = 0
            for x, y, zoom, seconds in d.get("camera", []):
                camera.append(seg("camera", at, seconds, self.make("SetCameraTransformScriptingActionConfig",
                    TargetData={"Source": 0, "TargetSUID": 0, "Position": {"X": float(x), "Y": float(y)}, "PositionMethod": 0},
                    Position=world((x, y)), CameraTargetValues={"Position": {"X": float(x), "Y": float(y)}, "Rotation": 0.0,
                    "Zoom": float(zoom), "Duration": 0.0, "Tilt": 0.0, "FieldOfView": 0.0, "DofIntensity": 0.0,
                    "DofFocusDistanceModifier": 0.0})))
                at += seconds
            end = max(at, t)
            camera.append(seg("home", end, 2, self.make("ResetCameraToBattleslotScriptingActionConfig", BattleSlotId=1,
                                                        Immediately=False, Duration=2.0)))
            fog = [seg("fog off", 0, 1, self.make("ToggleFogOfWarScriptingActionConfig", ToggleValue=False)),
                   seg("fog on", end, 1, self.make("ToggleFogOfWarScriptingActionConfig", ToggleValue=True))]
        track = lambda kind, i, segs, **f: {"$type": BP + "ScriptingEditorTimeline" + kind + "TrackConfig" + LIB, "ID": i, "Segments": segs, **f}
        master = lambda kind, i, tracks: {"$type": BP + "ScriptingEditorTimeline" + kind + "MasterTrackConfig" + LIB, "ID": i, "Tracks": tracks}
        plays = []
        for speaker, segs in segments.items():
            el += 1
            plays.append(track("Play", el, segs, ActorName=speaker))
        tracks = [master("Logic", 1, []),
                  master("Camera", 2, [track("Settings", 3, []), track("Effects", 4, []), track("CameraPosition", 5, camera)]),
                  master("Audio", 6, [track("Volume", 7, []), track("Reverb", 8, [])]), master("Dialog", 9, plays)]
        if fog:
            tracks.append(master("Environment", 13, [track("FogOfWar", 14, fog)]))
        self.dialogs[name] = {"Identifier": name, "DialogLines": lines}
        self.timelines[name] = {"SUID": self.dialog_ids[short], "NextTimelineElementId": el + 1,
                                "TimelineType": 0 if d.get("cutscene") else 1, "Identifier": name, "MasterTracks": tracks,
                                "ResetCameraOnEnd": False, "ResetCameraDuration": 0, "CaptureUI": False, "UseFreeCamera": False,
                                "CanSkip": True, "Version": {"Version": "0.0.13"}}

    def outcome(self, suid, name, cond, visible=True, level=0, result=0, enabled=True):
        return {"$type": BP + "CustomScriptingOutcomeConfig" + LIB, "SUID": suid, "TemplateIdentifier": "", "Name": name,
                "Description": "", "Enabled": enabled, "Visible": visible, "Level": level, "OverrideIcon": False, "Result": result,
                "Trigger": 2, "TimelineSUID": -1, "SubOutcomes": [], "SubOutcomeValidationType": 0, "TemplateOverrides": [],
                "Template": "Custom", "PlayEndSequence": False, "EndSequencePosition": world((0, 0)), "Condition": cond,
                "ShowConditionCounter": False,
                "ProgressCounter": {"$type": BP + "ConditionOutcomeProgressCounterConfig" + LIB}, "Dynamic": False}

    def build(self):
        s, d, new = self.s, self.data, self.s["id"]
        for part in (self.scenario, self.field, self.plan):
            part["Identifier"] = new
        keep = s.get("keepUnits", {"1": True, "2": True})
        gone = set(s.get("removeActions", []))
        d["InstantActions"] = [a for a in d["InstantActions"] if a["SUID"] not in gone and not (
            "SpawnUnitScripting" in a["$type"] and not keep.get(str(a["BattleSlotId"]), True))]
        for a in d["InstantActions"]:
            a["ScriptGroupSUIDs"] = []
            if "BehaviourSUID" in a and a["BehaviourSUID"] not in {b["SUID"] for b in d["Behaviours"]}:
                a["BehaviourSUID"] = -1
        for name, dialog in s.get("dialogs", {}).items():
            self.dialog(name, dialog)
        # the game leaves the camera at the map's origin unless something moves it
        start = {"id": "camera_home", "when": {"at": 0}, "do": [{"camera": "home"}]}
        self.events[start["id"]] = self.id()
        d["Triggers"] = [self.event(e) for e in [start, *s["events"]]]
        mine = [self.outcome(self.objectives[o["id"]], self.key("objective", o["id"]), self.condition(o["done"]),
                             level={"primary": 0, "secondary": 1}[o.get("level", "primary")], result=0 if o.get("win") else 3,
                             enabled=o.get("start", True)) for o in s["objectives"]]
        for o in s["objectives"]:
            for end in ("_Title", "_title"):
                self.texts[self.key("objective", o["id"]) + end] = o["text"]
        self.scenario["TeamConfigs"][0]["Outcomes"] = mine
        self.scenario["TeamConfigs"][1]["Outcomes"] = [self.outcome(self.id(), self.key("lost"),
                                                                   self.condition(s.get("loseWhen", {"hqLost": 1})), visible=False)]
        self.scenario["StartsWithTimeline"] = bool(s.get("startsWithCutscene"))
        d["ScriptGroups"] = list(self.groups.values())
        d["GlobalVariables"] = [{"SUID": i, "Type": 0, "Variable": {"$type": BP + "BooleanScriptingVariable" + LIB, "Identifier": n,
                                 "Type": 0, "Value": {"$type": BP + "BooleanScriptingVariableValue" + LIB, "Value": False, "Type": 0}}}
                                for n, i in self.flags.items()]
        d["WaveSequences"], d["IsTutorial"] = [], False
        d["ResourceConfig"]["DefaultResourceConfig"].update(s.get("resources", {}))
        d["NextSUID"] = self.next + 1

    def write(self, out):
        if out.exists():
            shutil.rmtree(out)
        home = out / "config" / "BattlePlans" / self.s["id"]
        (home / "Dialog").mkdir(parents=True)
        dump = lambda p, o: p.write_text(json.dumps(o, indent=1, ensure_ascii=False))
        dump(out / "scenario.json", self.scenario)
        dump(out / "battlefield.json", self.field)
        dump(out / "battleplan.json", self.plan)
        dump(out / "meta.json", {"title": self.s["title"], "description": self.s["description"], "source": self.s["canvas"],
                                 "texts": self.texts})
        for n, o in self.dialogs.items():
            dump(home / "Dialog" / f"{n}.json", o)
        for n, o in self.timelines.items():
            dump(home / f"{n}.json", o)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", type=Path)
    ap.add_argument("--test", choices=("win", "lose"))
    ap.add_argument("--out", type=Path, default=ROOT / "out")
    a = ap.parse_args()
    spec = json.loads(a.spec.read_text())
    if a.test:
        done = next((o["done"] for o in spec["objectives"] if o.get("win")), {"hqLost": 2})
        end = {"set": done["flag"]} if a.test == "win" and "flag" in done else {"killAll": "structures", "slot": 2 if a.test == "win" else 1}
        spec["events"].append({"id": "test_end", "when": {"at": spec.get("testAt", 100)}, "do": [{"message": f"TEST: {a.test}"}, end]})
    m = Mission(spec)
    m.build()
    m.write(a.out / spec["id"])
    print(f"{spec['id']}: {len(spec['events'])} events, {len(m.dialogs)} dialogs, {len(m.texts)} texts -> {a.out / spec['id']}")


if __name__ == "__main__":
    main()
