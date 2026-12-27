#!/usr/bin/env python3
"""Compile a mission spec (missions/<id>.json, our own text and numbers) into a pack for the DoW4 Custom Maps plugin.

    build_mission.py missions/m01.json [--test win|lose|play|scenes|ai] [--out DIR]

A mission is built on a shipped campaign mission (its "canvas"): map, starting bases, resource points and neutral
objects stay, all of its own scripting, objectives, timelines and dialogs go, and the spec's take their place.
The pack holds game data: local use only, never publish it. --test adds a trigger that fulfils the winning
objective (or removes the player's headquarters) after "testAt" seconds, so a run without a player reaches the end.
--test play adds the spec's "testPlay" events instead: a strong army that plays the mission through.
--test ai lets the game's own skirmish AI (medium) play the player's side: the nearest thing to a balance test.
--test scenes only plays the dialogs one after the other, each with the units its event brings.

Spec:
  id, canvas, title, description
  keepUnits      keep the canvas's starting units: {"1": true, "2": false}
  removeActions  SUIDs of starting actions of the canvas to leave out
  clearSlots     [3]: players of the canvas that start with nothing at all
  groups         {name: [SUIDs of starting actions of the canvas]}: buildings or units to watch or order
  resources      {"Requisition": n, ...} overrides of the starting resources
  objectives     [{id, text, level: primary|secondary, start: bool, win: bool, at: [x, y] (map marker), done: condition}]
                 condition: {"flag": f, "is": false} | {"hqLost": slot} | {"groupDead": g}
  loseWhen       hqLost, groupDead or heroDown (default: player HQ lost); off during a "stay" cutscene
  events         [{id, when, do: [...], on: bool}]     on = armed from the start (default true)
     when        {"at": s} | {"every": s} | {"groupDead": g} | {"allDead": [g, ...]} | {"hqLost": slot}
                 | {"groupDead": g, "gone": true} (also true when its units vanish without dying, as a C'tan may; true for a
                   group that has not spawned yet, so arm it with "on" well after the spawn)
                 | {"heroDown": g} (a fallen hero is "downed"; not seen firing yet) | {"near": [x, y], "radius": r, "slot": 1 or "by": g} | {"said": dialog} | {"called": true}
     do          {"say": dialog} | {"spawn": [[unit, x, y], ...], "slot": n, "group": g, "attack": [x, y]}
                 | {"order": g, "attack": [x, y]} | {"set": flag} | {"objective": id} | {"on": event} | {"off": event}
                 | {"call": event} | {"message": text, "seconds": s} | {"ping": [x, y]} | {"ai": bool, "slot": n}
                 | {"give": "Requisition"|"Power", "amount": n, "slot": 1} | {"end": "win"|"lose"} | {"camera": "home"}
                 | {"killAll": "structures"|"units", "slot": n} | {"wait": s} (what follows comes s seconds later)
                 | {"cue": name} | {"possess": g, "slot": n} (the group's units go over to that player as they are)
                 | {"turn": g, "into": [unit, ...], "slot": n, "group": g2, "attack": [x, y]} (the group is taken away and these
                   stand where it stood: a squad that falls to Chaos)
                 | {"bombard": [[x, y], ...], "every": s, "as": plasma|laser|doomsday|void|barrel, "shake": 0-1} (one blast per s seconds)
                 | {"stratagem": id, "at": [x, y], "slot": n} | {"shake": power, "seconds": s} | {"fade": "out"|"in", "seconds": s}
                 | {"area": [[x, y], ...]} (the playable area from now on) | {"fog": bool}
                 | {"kill": g, "quietly": bool} (the group falls dead, or is simply gone)
                 | {"march": g, "to": [x, y]} (walk without fighting) | {"heal": slot, "to": percent}
                 | {"build": [[structure, x, y], ...], "slot": n, "group": g}
  "if" beside "when": [condition, ...] all of them must hold when the trigger fires; more conditions there: {"campaignFlag": f},
                 {"count": name, "is"|"atLeast"|"below": n}, any of them with "not": true. More actions: {"campaignFlag": f} (kept in the
                 campaign's save; "--flags a,b" says which are set in a build outside a campaign), {"add": n, "to": count}
  sets, start    see film/Entry.cs: places with buildings, figures, lights and effects; "start" = a cue that holds from the first second
  dialogs        {id: {film: {length, sets, shots, tracks, clips, presets, hits}} (a cutscene played by the film engine; "lines" as below)
                 or {id: {lines: [[speaker, text, seconds], ...] (speaker null = a pause), cutscene: bool, stay: bool,
                 shots: [{at: [x, y], to: [x, y], rot: [a, b], zoom: [a, b], tilt: [a, b], seconds: n}, ...],
                 calls: [[second, event], ...]}}
                 stay = the camera does not return to the player (last scene of a mission)
  slotPacks      {"2": "dae"}: slots that play a faction pack of DoW4 Factions (their faction must be the pack's donor;
                 units and buildings are named by the donor's ids and become the pack's)
  speakers       {"speaker_chaplain": "Chaplain Ossian"}: the name shown with a portrait in this mission (missions with films only)
  cues           {name: {light: Dawn|Morning|Noon|Afternoon|Dusk|Night, sun: degrees, seconds: n}}, in story order. Played by the
                 campaign plugin (plugin/Stage.cs) when an event says {"cue": name}; other plugins can listen for the name
  light, sun     the mission's own time of day and sun angle (default: the canvas's)
  nudge          metres a blocked place may be moved to free ground (default 0: an error); moved places are listed
  replace        {SUID: structure}: other buildings for starting actions of the canvas
  testAt, testPlay   see --test
"""
import argparse
import copy
import functools
import json
import math
import re
import shutil
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DUMP = ROOT.parent / "dow4-mods" / "dumps" / "build-27447005"
BP = "KingArt.BattleLib.BattlePlan."
LIB = ", KingArt.BattleLib.Public"
COMPARE = {"is": 0, "atLeast": 3, "below": 4}
LIGHTS = ("Dawn", "Morning", "Noon", "Afternoon", "Dusk", "Night")
# name: (explosion, impact damage, blast damage, force, radius, armour penetration), numbers from the shipped missions
BLASTS = {"plasma": ("aoe_prjctl_adm_knightcastellan_plasmadecimator", 120, 20, 20, 8, 10),
          "laser": ("aoe_prjctl_spm_repulsorexec_heavylaserdestroyer", 280, 15, 17, 10, 10),
          "doomsday": ("aoe_prjctl_nec_doomstalker_doomsdayblaster", 240, 15, 19, 7, 9),
          "void": ("expl_nec_voiddragon_destruction", 0, 0, 60, 30, 8),
          "barrel": ("destructible_explosion_01", 0, 0, 0, 0, 0)}


sys.path.insert(0, str(ROOT.parent / "dow4-mods" / "tools"))
from mapgeo import MapGeo  # noqa: E402


class SpecError(Exception):
    pass


@functools.cache
def known_units():
    return " ".join(sorted(set(re.findall(r'"unit_[a-z0-9_\\-]+"', "".join(
        p.read_text() for p in (DUMP / "battleplans").glob("*_c0*.json"))))))


@functools.cache
def known_structures():
    return set(re.findall(r'"(bdg_[a-z0-9_]+)"', "".join(
        p.read_text() for p in (DUMP / "battleplans").glob("*_c0*.json"))))


def model_file(model):
    pack, name = model.split("/")
    for p in sorted(ROOT.parent.glob("dow4-*/pack/pack.json")):
        if re.search(rf'^\s*"id": *"{pack}"', p.read_text(), re.M):  # some packs have comments in the file
            f = p.parent.parent / "out" / "models" / f"{name}.tyrm"
            if f.exists():
                return f
    raise SpecError(f"no model '{model}'")


@functools.cache
def clips_of(model):
    import gzip
    import struct
    b, o = gzip.open(model_file(model)).read(), 12
    u32 = lambda at: struct.unpack_from("<I", b, at)[0]
    skip = lambda at: at + 2 + struct.unpack_from("<H", b, at)[0]
    joints = u32(8)
    for _ in range(joints):
        o = skip(o) + 44
    n, o = u32(o), o + 4
    for _ in range(n):
        o = skip(o)
        o += 4 + u32(o)
    o += 4 + u32(o) * 56 + 64 * joints
    n, o = u32(o), o + 4
    for _ in range(n):
        o += 8 + 4 * u32(o + 4)
    o += 24
    n, o, names = u32(o), o + 4, []
    for _ in range(n):
        end = skip(o)
        names.append(b[o + 2:end].decode())
        o = end + 9 + 40 * joints * u32(end + 4)
    return names


def world(p):
    return {"$type": BP + "WorldScriptingPosition" + LIB, "Position": {"X": float(p[0]), "Y": float(p[1])}}


class Mission:
    def __init__(self, spec):
        self.s = spec
        self.next = 1_000_000  # far above every id of the canvas
        self.texts, self.dialogs, self.timelines, self.films, self.when_said = {}, {}, {}, {}, {}
        c = spec["canvas"]
        self.scenario, self.field, self.plan = (json.loads((DUMP / k / f"{c}.json").read_text())
                                                for k in ("scenarios", "battlefields", "battleplans"))
        self.data = self.plan["Data"]
        self.geo = MapGeo(self.field)
        self.groups = {}
        self.flags, self.counts, self.moved = {}, {}, []
        self.flags_set = spec.get("flagsSet")  # None = ask the campaign
        self.used = set()
        actions = {a["SUID"] for a in self.data["InstantActions"]}
        self.canvas_groups = {}
        for name, suids in spec.get("groups", {}).items():
            if not set(suids) <= actions:
                raise SpecError(f"group '{name}': the canvas has no starting action {sorted(set(suids) - actions)}")
            self.canvas_groups[name] = suids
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
        space = "KingArt.BattleLib.Public.BattlePlan.Actions.Instant.InstantActions." if kind == "SetCampaignFlagScriptingActionConfig" else BP
        return {"$type": space + kind + LIB, "SUID": self.id(), "Enabled": True, **fields}

    def look(self, table, name, what):
        if name not in table:
            raise SpecError(f"unknown {what} '{name}' (known: {', '.join(map(str, table))})")
        return table[name]

    def group(self, name):
        if name not in self.groups:
            self.groups[name] = {"SUID": self.id(), "Identifier": name, "Members": list(self.canvas_groups.get(name, [])),
                                 "IsInternal": False}
        return self.groups[name]

    def flag(self, name):
        if name not in self.flags:
            self.flags[name] = self.id()
        return self.flags[name]

    def all_of(self, slot, what):
        """The game's own group of all units or structures of a player; its number differs from map to map."""
        s = next(s for s in self.scenario["BattleSlotsConfig"]["BattleSlotConfigs"]["items"] if s["BattleSlotId"] == slot)
        return s["AllUnitsScriptGroupId" if what == "units" else "AllStructuresScriptGroupId"]

    def units_of(self, group):
        return [u[0] for e in self.s["events"] for d in e["do"] if d.get("group") == group for u in d.get("spawn", [])]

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
                    "Comparison": 0, "ValueB": {"$type": kind % "ExplicitBoolSValue", "Value": c.get("is", True)}}
        if "campaignFlag" in c:
            invert = bool(c.get("not"))
            if self.flags_set is None:
                return {"$type": kind % "CampaignFlagSetConditionConfig", **base, "Identifier": "CampaignFlagSet",
                        "InvertCondition": invert, "CampaignFlagIdentifier": self.campaign_flag(c["campaignFlag"])}
            return self.condition({"flag": "true" if (c["campaignFlag"] in self.flags_set) != invert else "false"})
        if "count" in c:
            how = next(k for k in ("is", "atLeast", "below") if k in c)
            o = self.condition({"flag": "true"})
            o.update(Comparison=COMPARE[how],
                     ValueA={"$type": kind % "IntGlobalVariableSValue", "VariableSUID": self.count(c["count"])},
                     ValueB={"$type": kind % "ExplicitIntSValue", "Value": int(c[how])}, InvertCondition=bool(c.get("not")))
            return o
        if "hqLost" in c:
            return {"$type": kind % "HeadquartersLostScriptingConditionConfig", **base, "Identifier": "HeadquarterLost",
                    "BattleSlotId": c["hqLost"]}
        if "allDead" in c:
            return {"$type": kind % "AndScriptingConditionConfig", **base, "Identifier": "And",
                    "Conditions": [self.condition({"groupDead": g}) for g in c["allDead"]]}
        if "heroDown" in c:
            return {"$type": kind % "ScriptGroupContainsDownedHeroScriptingConditionConfig", **base, "Identifier": "ContainsDownedHero",
                    "ScriptGroupSUID": self.group(c["heroDown"])["SUID"]}
        if "groupDead" in c and any("uniq" in u for u in self.units_of(c["groupDead"])):
            raise SpecError(f"group '{c['groupDead']}' holds a hero; the game keeps fallen heroes as downed, "
                            "so \"groupDead\" is not proven to fire: use \"heroDown\"")
        if "groupDead" in c:
            return {"$type": kind % "ScriptGroupEmptyScriptingConditionConfig", **base, "Identifier": "ScriptGroupEmpty",
                    "ScriptGroupSUID": self.group(c["groupDead"])["SUID"], "GroupMustExist": not c.get("gone", False)}
        raise SpecError(f"unknown condition {c}")

    # ---- actions
    def sequence(self, todo):
        """Actions in order; after a {"wait": s} the rest goes into the steps of an action sequence (delays add up)."""
        now, steps = [], []
        flat = []
        for d in todo:
            if "bombard" in d:
                for i, at in enumerate(d["bombard"]):
                    flat += ([{"wait": d.get("every", 1)}] if i else []) + [{"blast": at, "as": d.get("as", "plasma")}]
                    if d.get("shake"):
                        flat.append({"shake": d["shake"], "seconds": 1})
            else:
                flat.append(d)
        for d in flat:
            if "wait" in d:
                steps.append({"Delay": int(d["wait"]), "Actions": []})
            else:
                (steps[-1]["Actions"] if steps else now).extend(self.actions(d))
        if steps:
            now.append(self.make("ActionSequenceScriptingActionConfig", Identifier="", Steps=steps))
        return now

    def room(self, x, y, what, wide=2):
        """The place itself, or with "nudge": metres in the spec the nearest free ground that far away."""
        reach = self.s.get("nudge", 0)
        if not self.geo.blocked(x, y) and (not reach or self.geo.clearance(x, y) >= wide):
            return x, y
        for r in range(2, reach + 1, 2):
            near = [(x + r * math.cos(k * math.pi / 12), y + r * math.sin(k * math.pi / 12)) for k in range(24)]
            free = [p for p in near if not self.geo.blocked(*p) and self.geo.clearance(*p) >= wide]
            if free:
                p = max(free, key=lambda q: self.geo.clearance(*q))
                self.moved.append(f"{what} {x},{y} -> {p[0]:.0f},{p[1]:.0f}")
                return round(p[0], 1), round(p[1], 1)
        raise SpecError(f"{what} at {x}, {y} is on blocked ground")

    def spawn(self, unit, x, y, slot, group):
        if x is None:
            x = y = 0  # the caller gives the place
        else:
            x, y = self.room(x, y, unit)
        if not re.search('"%s"' % re.escape(unit), known_units()):
            raise SpecError(f"no shipped mission spawns a unit '{unit}'")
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

    def campaign_flag(self, name):
        return "own_" + re.sub(r"[^a-z0-9]+", "_", name.lower())

    def count(self, name):
        if name not in self.counts:
            self.counts[name] = self.id()
        return self.counts[name]

    def cue_name(self, name):
        self.look(self.s.get("cues", {}), name, "cue")
        return f"cue_{self.key(name)}"

    def structure(self, identifier, x, y, slot, group):
        if identifier not in known_structures():
            raise SpecError(f"no shipped mission has a building '{identifier}'")
        x, y = self.room(x, y, identifier, 9)
        a = self.make("SpawnStructureScriptingActionConfig", ScriptGroupSUIDs=[], BattleSlotId=slot, PositionType=0,
                      SpawnPosition=world((x, y)), Position={"X": float(x), "Y": float(y)}, PositionScriptGroupSUID=-1,
                      PositionVariableSUID=-1, ScriptGroupPositionMethod=0, Direction=0.0, StructurePhaseToSpawnIn=6,
                      SkipTransitionAnimation=True, StructureIdentifier=identifier, HasPreappliedUpgrade=False,
                      PreapliedUpgradeIdentifiers=[], InstantUpgrade=False, HasPreappliedResearch=False, InstantResearch=False,
                      PreappliedResearchIdentifier="", Invulnerable=False, EnabledForCampaignAI=True, VisualBattleSlotId=-100)
        if group:
            g = self.group(group)
            a["ScriptGroupSUIDs"] = [g["SUID"]]
            g["Members"].append(a["SUID"])
        return a

    def order(self, group, to):
        to = self.room(*to, f"target of '{group}'")
        return self.make("AttackMoveToScriptingActionConfig", ScriptGroupSUID=self.group(group)["SUID"],
                         TargetData={"Source": 0, "TargetSUID": 0, "Position": {"X": 0.0, "Y": 0.0}, "PositionMethod": 0},
                         Position=world(to), ShouldCollectCollectibles=False, ShouldFocusTargetSuid=False,
                         AttackOptionsAssembler="AttackEntityAssembler")

    def actions(self, d):
        if "say" in d:
            return [self.make("StartTimelineScriptingActionConfig", TimelineSUID=self.look(self.dialog_ids, d["say"], "dialog"))]
        if "spawn" in d:
            out = [self.spawn(u, x, y, d["slot"], d.get("group")) for u, x, y in d["spawn"]]
            for a in out:
                a["HealthPercent"] = d.get("health", 100)
            if "attack" in d:
                if "group" not in d:
                    raise SpecError("a spawn with \"attack\" needs a \"group\"")
                out.append(self.order(d["group"], d["attack"]))
            return out
        if "order" in d:
            return [self.order(d["order"], d["attack"])]
        if "campaignFlag" in d:
            return [self.make("SetCampaignFlagScriptingActionConfig", FlagIdentifier=self.campaign_flag(d["campaignFlag"]))]
        if "add" in d:
            return [self.make("SetOrAdjustGlobalVariableScriptingActionConfig", VariableSUID=self.count(d["to"]), VariableName="",
                              AdjustmentType=0, SetType=0, LocalVariableType=0, TargetVariableSUID=-1,
                              AdjustmentValue={"$type": BP + "BooleanScriptingVariableValue" + LIB, "Value": False, "Type": 0},
                              Value={"$type": BP + "ExplicitIntSValue" + LIB, "Value": int(d["add"])})]  # the game reads this one only
        if "cue" in d:
            return self.actions({"set": self.cue_name(d["cue"])})
        if "possess" in d:
            return [self.make("SwitchEntityBattleSlotScriptingActionConfig", Source=0, ScriptGroupSUID=self.group(d["possess"])["SUID"],
                              NewBattleSlotId=d["slot"], ShowIngameNotification=True, ShouldRemoveBehaviour=True, UnlockForAI=False)]
        if "turn" in d:
            old, out = self.group(d["turn"])["SUID"], []
            for u in d["into"]:
                a = self.spawn(u, None, None, d["slot"], d.get("group"))
                a["SpawnPosition"] = {"$type": BP + "ScriptGroupScriptingPosition" + LIB, "ScriptGroupSUID": old, "Method": 0}
                out.append(a)
            out.append(self.make("RemoveEntitiesScriptingActionConfig", Source=0, ScriptGroupSUIDs=[old], RemovalType=1))
            if "attack" in d:
                out.append(self.order(d["group"], d["attack"]))
            return out
        if "blast" in d:
            kind, impact, blast, force, radius, ap = self.look(BLASTS, d["as"], "blast")
            value = lambda v: {"Overridden": False, "Value": float(v)}
            return [self.make("SpawnExplosionScriptingActionConfig", ConfigIdentifier=kind, OriginType=0, Origin={"X": 0.0, "Y": 0.0},
                              Position=world(d["blast"]), OriginScriptGroupSUID=-1, OriginVariableSUID=-1, ScriptGroupOriginMethod=0,
                              ImpactDamageValue=value(impact), BlastDamageValue=value(blast), ForceValue=value(force),
                              ImpactRadiusValue=value(radius), ArmorPenetrationValue=value(ap),
                              InvulnerabilitySavePenetrationValue=value(0))]
        if "stratagem" in d:
            return [self.make("ExecuteStratagemScriptingActionConfig", BattleSlot=d["slot"], StratagemIdentifier=d["stratagem"],
                              ForceExecute=True, WithoutDelay=False, Position=world(d["at"]),
                              TargetData={"Source": 0, "TargetSUID": 0, "Position": world(d["at"])["Position"], "PositionMethod": 0})]
        if "shake" in d:
            return [self.make("CameraShakeScriptingActionConfig", Duration=float(d.get("seconds", 2)), Intensity=float(d["shake"]))]
        if "fade" in d:
            return [self.make("FadeCameraScriptingActionConfig", StateTime=float(d.get("seconds", 1.5)),
                              FadeOut={"out": True, "in": False}[d["fade"]])]
        if "area" in d:
            return [self.make("ModifyPlayableAreaScriptingActionConfig",
                              ModifiedPlayableArea=[{"X": float(x), "Y": float(y)} for x, y in d["area"]])]
        if "fog" in d:
            return [self.make("ToggleFogOfWarScriptingActionConfig", ToggleValue=bool(d["fog"]))]
        if "build" in d:
            return [self.structure(s, x, y, d["slot"], d.get("group")) for s, x, y in d["build"]]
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
        if "ping" in d:
            return [self.make("ShowMinimapPingScriptingActionConfig", TargetPosition={"X": 0.0, "Y": 0.0}, Position=world(d["ping"]),
                              PingSizeMultiplier=1.0, UseCustomColor=False, CustomColor={"R": 1.0, "G": 1.0, "B": 1.0, "A": 1.0})]
        if "give" in d:
            return [self.make("SetResourceAmountScriptingActionConfig", Adjustment=1, Amount=float(d["amount"]),
                              Resource={"Requisition": 0, "Power": 1}[d["give"]], BattleSlotId=d.get("slot", 1))]
        if "end" in d:
            return [self.make("TriggerMatchResultScriptingActionConfig", OutcomeResultType={"win": 0, "lose": 1}[d["end"]],
                              PlayEndSequence=False, EndSequencePosition=world((0, 0)))]
        if d.get("camera") == "home":
            return [self.make("ResetCameraToBattleslotScriptingActionConfig", BattleSlotId=1, Immediately=True, Duration=0.0)]
        if "kill" in d:
            return [self.make("RemoveEntitiesScriptingActionConfig", Source=0, ScriptGroupSUIDs=[self.group(d["kill"])["SUID"]],
                              RemovalType=1 if d.get("quietly") else 0)]
        if "march" in d:
            to = self.room(*d["to"], f"way of '{d['march']}'")
            return [self.make("MoveToScriptingActionConfig", ScriptGroupSUID=self.group(d["march"])["SUID"], Source=0,
                              TargetData={"Source": 0, "TargetSUID": 0, "Position": {"X": 0.0, "Y": 0.0}, "PositionMethod": 0},
                              Position=world(to), Direction=0.0, EndDirection={"Enabled": False, "Value": 0.0})]
        if "heal" in d:
            return [self.make("SetScriptGroupHealthPercentScriptingActionConfig", Source=0,
                              ScriptGroupSUID=self.all_of(d["heal"], "units"), HealtValueSource=0, GlobalVariableSUID=0, HealthPercentType=1,
                              AssignmentType=2, HealthPercent=int(d["to"]), Range={"X": 0, "Y": 100})]
        if "killAll" in d:
            g = self.all_of(d["slot"], d["killAll"])
            return [self.make("RemoveEntitiesScriptingActionConfig", Source=0, ScriptGroupSUIDs=[g], RemovalType=0)]
        raise SpecError(f"unknown action {d}")

    def event(self, e):
        w = e["when"]
        t = {"Tag": 0, "Identifier": e["id"], "OneShot": "every" not in w}
        if "at" in w or "every" in w:
            kind = "TimedScriptingTriggerConfig"
            t.update(DelayInSeconds=float(w.get("at", w.get("every"))), IntervalInSeconds=float(w.get("every", 0)))
        elif "heroDown" in w:
            # a fallen hero stays in the game, downed, so nothing is ever removed: look every 2 seconds
            kind = "TimedScriptingTriggerConfig"
            t.update(DelayInSeconds=2.0, IntervalInSeconds=2.0, Condition=self.condition(w))
        elif "near" in w:
            kind = "StaticUnitProximityScriptingTriggerConfig"
            t.update(Position={"X": float(w["near"][0]), "Y": float(w["near"][1])}, Range=float(w["radius"]),
                     ScriptGroupSUID=self.group(w["by"])["SUID"] if "by" in w else self.all_of(w.get("slot", 1), "units"), Tag=3)
        elif "said" in w:
            kind = "TimelineFinishedScriptingTriggerConfig"
            t["TimelineSUID"] = self.look(self.dialog_ids, w["said"], "dialog")
        elif "groupDead" in w or "allDead" in w or "hqLost" in w:
            kind = "EntityRemovedScriptingTriggerConfig"
            t["Condition"] = self.condition(w)
        elif w.get("called"):
            kind = "NamedScriptingTriggerConfig"
        else:
            raise SpecError(f"unknown trigger {w}")
        if e.get("if"):
            conds = [self.condition(c) for c in e["if"]] + ([t["Condition"]] if "Condition" in t else [])
            t["Condition"] = conds[0] if len(conds) == 1 else {"$type": BP + "AndScriptingConditionConfig" + LIB, "SUID": self.id(),
                "Description": "", "InvertCondition": False, "Enabled": True, "Identifier": "And", "Conditions": conds}
        t["Actions"] = self.sequence(e["do"])
        t["ElseActions"] = []
        # "group dead" waits until the group exists: it is armed by the event that spawns the group, or by "on"
        return {"$type": BP + kind + LIB, "SUID": self.events[e["id"]], "Enabled": e.get("on", True), **t}

    # ---- dialogs: a file with the lines and a timeline that plays them
    def dialog(self, short, d):
        # the game only loads timelines named ig_* (cutscene, stops the game's HUD) or bs_* (talk during play)
        name = ("ig_" if d.get("cutscene") else "bs_") + short
        lines, segments, camera, t, el = [], {}, [], 0, 19
        for i, (speaker, text, seconds) in enumerate(d["lines"]):
            if speaker is None:
                t += seconds
                continue
            guid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{self.s['id']}/{name}/{i}"))
            key = f"dialog_{self.key(name, str(i))}"
            self.texts[key] = text
            lines.append({"Id": guid, "SpeakerKey": speaker, "DialogKey": key, "Directions": "", "SpeakerPosition": 0})
            if d.get("film"):
                self.when_said.setdefault(short, []).append((t, seconds, speaker, text))
            segments.setdefault(speaker, []).append({"DisplayName": f"DialogLine{i}", "TimeStart": t, "TimeDuration": seconds,
                "Action": self.make("PlayDialogLineScriptingActionConfig", GUID=guid, DialogConfigIdentifier=name), "IsExecuted": False})
            t += seconds
        seg = lambda n, at, dur, a: {"DisplayName": n, "TimeStart": at, "TimeDuration": dur, "Action": a, "IsExecuted": False}
        fog, calls = [], [seg(e, at, 1, self.make("CallNamedTriggerScriptingActionConfig", TriggerSUID=self.look(self.events, e, "event")))
                          for at, e in d.get("calls", [])]
        if d.get("film"):
            at = self.film(name, short, d, t, camera, seg)
        elif d.get("cutscene"):
            at = 0
            for i, shot in enumerate(d["shots"]):
                a0, b0 = shot["at"], shot.get("to", shot["at"])
                step = {"X": (b0[0] - a0[0]) / 3, "Y": (b0[1] - a0[1]) / 3}
                edge = {"ForceSmoothEdge": True, "Previous": {k: -v for k, v in step.items()}, "Next": step}
                pair = lambda k, default: (shot[k] * 2)[:2] if k in shot else [default, default]
                ends = [{"Position": {"X": float(q[0]), "Y": float(q[1])}, "Rotation": float(pair("rot", 0)[n]),
                         "Zoom": float(pair("zoom", 0.7)[n]), "Duration": float(shot["seconds"] * n), "Tilt": float(pair("tilt", -15)[n]),
                         "FieldOfView": 0.0, "DofIntensity": 0.0, "DofFocusDistanceModifier": 0.0} for n, q in enumerate((a0, b0))]
                # a cut to the first frame, then the move
                camera.append(seg(f"cut {i}", at, 1, self.make("SetCameraTransformScriptingActionConfig",
                    TargetData={"Source": 0, "TargetSUID": 0, "Position": ends[0]["Position"], "PositionMethod": 0},
                    Position=world(a0), CameraTargetValues=copy.deepcopy(ends[0]))))
                camera.append(seg(f"move {i}", at, shot["seconds"], self.make("FollowCameraPathScriptingActionConfig",
                    ControlPoints={"0": edge, "1": copy.deepcopy(edge)}, ModifiedDurations=[], LerpTargets=ends,
                    Duration=float(shot["seconds"]))))
                at += shot["seconds"]
            if at < t:
                raise SpecError(f"dialog '{short}': {at} s of camera for {t} s of lines")
        if d.get("cutscene"):
            fog = [seg("fog off", 0, 1, self.make("ToggleFogOfWarScriptingActionConfig", ToggleValue=False))]
            if not d.get("stay"):
                # after a film the picture is black for a moment: no need to fly home
                camera.append(seg("home", at, 2, self.make("ResetCameraToBattleslotScriptingActionConfig", BattleSlotId=1,
                                                           Immediately=bool(d.get("film")), Duration=0.0 if d.get("film") else 2.0)))
                fog.append(seg("fog on", at, 1, self.make("ToggleFogOfWarScriptingActionConfig", ToggleValue=True)))
        track = lambda kind, i, segs, **f: {"$type": BP + "ScriptingEditorTimeline" + kind + "TrackConfig" + LIB, "ID": i, "Segments": segs, **f}
        master = lambda kind, i, tracks: {"$type": BP + "ScriptingEditorTimeline" + kind + "MasterTrackConfig" + LIB, "ID": i, "Tracks": tracks}
        plays = []
        for speaker, segs in segments.items():
            el += 1
            plays.append(track("Play", el, segs, ActorName=speaker))
        tracks = [master("Logic", 1, [track("CleanArea", 15, calls)] if calls else []),
                  master("Camera", 2, [track("Settings", 3, []), track("Effects", 4, []), track("CameraPosition", 5, camera)]),
                  master("Audio", 6, [track("Volume", 7, []), track("Reverb", 8, [])]), master("Dialog", 9, plays)]
        if fog:
            tracks.append(master("Environment", 13, [track("FogOfWar", 14, fog)]))
        self.dialogs[name] = {"Identifier": name, "DialogLines": lines}
        self.timelines[name] = {"SUID": self.dialog_ids[short], "NextTimelineElementId": el + 1,
                                "TimelineType": 0 if d.get("cutscene") else 1, "Identifier": name, "MasterTracks": tracks,
                                "ResetCameraOnEnd": False, "ResetCameraDuration": 0, "CaptureUI": False, "UseFreeCamera": False,
                                "CanSkip": True, "Version": {"Version": "0.0.13"}}

    def film(self, name, short, d, talk, camera, seg):
        """The game's timeline only holds the time and the lines; film/Director.cs shows the pictures. The game's own camera is
        parked at the first set, so that sound and level of detail belong to the place we look at."""
        f = d["film"]
        sets = self.s.get("sets", {})
        for n in f["sets"]:
            self.look(sets, n, "set")
        length = f.get("length") or int(talk + 2)
        if length != int(length) or length < talk:
            raise SpecError(f"film '{short}': {length} s for {talk} s of lines (whole seconds)")
        starts = [x["t"] for x in f["shots"]]
        if starts != sorted(starts) or starts[0] != 0 or starts[-1] >= length:
            raise SpecError(f"film '{short}': shots must start at 0, come in order and before {length} s: {starts}")
        items = {f"{n}.{i['id']}": i for n in f["sets"] for i in sets[n]["items"] if "id" in i}
        for t in f.get("tracks", {}):
            if t.split(".")[0] not in ("look", "sun", "black", "white") and t.rsplit(".", 1)[0] not in items:
                raise SpecError(f"film '{short}': track '{t}' names nothing in {', '.join(f['sets'])}")
        for c in f.get("clips", []):
            who = self.look(items, c[1], f"figure in film '{short}'")
            if c[2] not in clips_of(who["model"]):
                raise SpecError(f"film '{short}': {who['model']} has no clip '{c[2]}': {', '.join(clips_of(who['model']))}")
        for _, light in f.get("presets", []):
            self.look(dict.fromkeys(LIGHTS), light, "light")
        at = sets[f["sets"][0]]["at"]
        here = {"Position": {"X": float(at[0]), "Y": float(at[1])}, "Rotation": 0.0, "Zoom": 0.6, "Duration": 0.0, "Tilt": -15.0,
                "FieldOfView": 0.0, "DofIntensity": 0.0, "DofFocusDistanceModifier": 0.0}
        camera.append(seg("film", 0, length, self.make("SetCameraTransformScriptingActionConfig",
            TargetData={"Source": 0, "TargetSUID": 0, "Position": here["Position"], "PositionMethod": 0},
            Position=world(at[:2]), CameraTargetValues=here)))
        self.films[name] = {"suid": self.dialog_ids[short], "length": length, "stay": bool(d.get("stay")), **{k: v for k, v in f.items() if k != "length"}}
        return length

    def outcome(self, suid, name, cond, visible=True, level=0, result=0, enabled=True, at=None):
        marker = {} if at is None else {"MiniMapMarker": {"SUID": self.id(), "TargetData": {"Source": 0, "TargetSUID": 0,
                  "Position": {"X": float(at[0]), "Y": float(at[1])}, "PositionMethod": 0}, "Position": world(at),
                  "Image": "ScriptingMiniMapSpriteAtlas$$quest_marker_gold", "Rotation": 0.0, "ImageSize": {"X": 60.0, "Y": 60.0},
                  "Duration": 0.0, "RotateWithCamera": True, "DisplayType": 0, "ToolTipTitle": name + "_Title"}}
        return {"$type": BP + "CustomScriptingOutcomeConfig" + LIB, "SUID": suid, "TemplateIdentifier": "", "Name": name,
                "Description": "", "Enabled": enabled, "Visible": visible, "Level": level, "OverrideIcon": False, "Result": result,
                "Trigger": 2, "TimelineSUID": -1, "SubOutcomes": [], "SubOutcomeValidationType": 0, "TemplateOverrides": [],
                "Template": "Custom", "PlayEndSequence": False, "EndSequencePosition": world((0, 0)), "Condition": cond,
                "ShowConditionCounter": False,
                "ProgressCounter": {"$type": BP + "ConditionOutcomeProgressCounterConfig" + LIB}, "Dynamic": False, **marker}

    def build(self):
        s, d, new = self.s, self.data, self.s["id"]
        for part in (self.scenario, self.field, self.plan):
            part["Identifier"] = new
        keep = s.get("keepUnits", {"1": True, "2": True})
        gone = set(s.get("removeActions", []))
        empty = set(s.get("clearSlots", []))
        d["InstantActions"] = [a for a in d["InstantActions"] if a["SUID"] not in gone and a.get("BattleSlotId") not in empty and not (
            "SpawnUnitScripting" in a["$type"] and not keep.get(str(a["BattleSlotId"]), True))]
        swaps = {int(k): v for k, v in s.get("replace", {}).items()}
        if not set(swaps) <= {a["SUID"] for a in d["InstantActions"]}:
            raise SpecError("replace: not a starting action of the canvas (or removed)")
        for a in d["InstantActions"]:
            if a["SUID"] in swaps:
                if swaps[a["SUID"]] not in known_structures() or "StructureIdentifier" not in a:
                    raise SpecError(f"replace: {a['SUID']} cannot become '{swaps[a['SUID']]}'")
                a["StructureIdentifier"] = swaps[a["SUID"]]
        for slot, pack in s.get("slotPacks", {}).items():
            own = next(b for b in self.scenario["BattleSlotsConfig"]["BattleSlotConfigs"]["items"] if b["BattleSlotId"] == int(slot))
            word = {1: "spm", 2: "ork", 3: "nec", 4: "adm"}[own["ChosenFaction"]]
            odd = sorted({i for a in d["InstantActions"] if a.get("BattleSlotId") == int(slot)
                          for i in [a.get("UnitIdentifier") or a.get("StructureIdentifier") or ""]
                          if re.match(r"(unit|bdg)_(spm|ork|nec|adm)_", i) and f"_{word}_" not in i})
            if odd:
                raise SpecError(f"slot {slot} plays '{pack}' on {word} rules, but the canvas gives it {', '.join(odd)}: "
                                "use replace or removeActions")
        if "light" in s:
            self.field["SceneLightingAsInt"] = LIGHTS.index(s["light"])
        if "sun" in s:
            self.scenario["LightRotation"] = float(s["sun"])
        for name, cue in s.get("cues", {}).items():
            if cue.get("light", "Night") not in LIGHTS:
                raise SpecError(f"cue '{name}': light is one of {', '.join(LIGHTS)}")
        for a in d["InstantActions"]:
            a["ScriptGroupSUIDs"] = [self.group(n)["SUID"] for n, m in self.canvas_groups.items() if a["SUID"] in m]
            if "BehaviourSUID" in a and a["BehaviourSUID"] not in {b["SUID"] for b in d["Behaviours"]}:
                a["BehaviourSUID"] = -1
        if s.get("sets"):
            self.flag("film_" + s["id"])  # how the film engine knows the mission
            for n, one in s["sets"].items():
                for i in one["items"]:
                    if "model" in i and i.get("clip") and i["clip"] not in clips_of(i["model"]):
                        raise SpecError(f"set '{n}': {i['model']} has no clip '{i['clip']}': {', '.join(clips_of(i['model']))}")
        yes = self.flag("true") if self.flags_set is not None else None
        for name, dialog in s.get("dialogs", {}).items():
            self.dialog(name, {**dialog, "cutscene": True} if "film" in dialog else dialog)
        # the defeat goes through a trigger, so that a closing cutscene can switch it off: a won mission stays won
        closing = {n for n, d in s.get("dialogs", {}).items() if d.get("stay")}
        lost = {"id": "defeat", "when": s.get("loseWhen", {"hqLost": 1}), "do": [{"set": "defeat"}]}
        self.events["defeat"] = self.id()
        s["events"] = [{**e, "do": [y for x in e["do"] for y in ([{"off": "defeat"}, x] if x.get("say") in closing else [x])]}
                       for e in s["events"]] + [lost]
        # the game leaves the camera at the map's origin unless something moves it
        start = {"id": "camera_home", "when": {"at": 0}, "do": [{"camera": "home"}]}
        self.events[start["id"]] = self.id()
        d["Triggers"] = [self.event(e) for e in [start, *s["events"]]]
        mine = [self.outcome(self.objectives[o["id"]], self.key("objective", o["id"]), self.condition(o["done"]),
                             level={"primary": 0, "secondary": 1}[o.get("level", "primary")], result=0 if o.get("win") else 3,
                             enabled=o.get("start", True), at=o.get("at")) for o in s["objectives"]]
        for o in s["objectives"]:
            for end in ("_Title", "_title"):
                self.texts[self.key("objective", o["id"]) + end] = o["text"]
        for team in self.scenario["TeamConfigs"][2:]:
            team["Outcomes"] = []  # a third side's goals point at scripting that is gone
        self.scenario["TeamConfigs"][0]["Outcomes"] = mine
        self.scenario["TeamConfigs"][1]["Outcomes"] = [self.outcome(self.id(), self.key("lost"),
                                                                   self.condition({"flag": "defeat"}), visible=False)]
        self.scenario["StartsWithTimeline"] = bool(s.get("startsWithCutscene"))
        d["ScriptGroups"] = list(self.groups.values())
        d["GlobalVariables"] = [{"SUID": i, "Type": 0, "Variable": {"$type": BP + "BooleanScriptingVariable" + LIB, "Identifier": n,
                                 "Type": 0, "Value": {"$type": BP + "BooleanScriptingVariableValue" + LIB, "Value": False, "Type": 0}}}
                                for n, i in self.flags.items()]
        for v in d["GlobalVariables"]:
            if v["Variable"]["Identifier"] == "true":
                v["Variable"]["Value"]["Value"] = True
        d["GlobalVariables"] += [{"SUID": i, "Type": 1, "Variable": {"$type": BP + "IntScriptingVariable" + LIB, "Identifier": n, "Type": 1,
                                  "Value": {"$type": BP + "IntScriptingVariableValue" + LIB, "Value": 0, "Type": 1}}}
                                 for n, i in self.counts.items()]
        d["WaveSequences"], d["IsTutorial"] = [], False
        d["ResourceConfig"]["DefaultResourceConfig"].update(s.get("resources", {}))
        d["NextSUID"] = self.next + 1

    def check(self, o, where):
        """The game's reader only accepts "$type" as the first key of an object."""
        if isinstance(o, dict):
            if "$type" in o and next(iter(o)) != "$type":
                raise SpecError(f"{where}: \"$type\" is not the first key")
            for k, v in o.items():
                self.check(v, f"{where}.{k}")
        elif isinstance(o, list):
            for i, v in enumerate(o):
                self.check(v, f"{where}[{i}]")

    def write(self, out):
        for name, o in (("scenario", self.scenario), ("plan", self.plan), *self.dialogs.items(), *self.timelines.items()):
            self.check(o, name)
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
        if self.s.get("slotPacks") or self.s.get("cues") or self.s.get("speakers"):
            dump(out / "stage.json", {"packs": self.s.get("slotPacks", {}), "names": self.s.get("speakers", {}),
                                      "cues": {self.cue_name(n): c for n, c in self.s.get("cues", {}).items()}})
        if self.s.get("sets"):
            cues = {self.cue_name(n): c for n, c in self.s.get("cues", {}).items()}
            (out / "film.json").write_text(json.dumps({"start": self.s.get("start", {}), "cues": cues, "films": self.films, "talks": {("ig_" if d.get("cutscene") else "bs_") + k: self.dialog_ids[k] for k, d in self.s["dialogs"].items() if "film" not in d}, "sets": self.s["sets"]}))
        for n, o in self.dialogs.items():
            dump(home / "Dialog" / f"{n}.json", o)
        for n, o in self.timelines.items():
            dump(home / f"{n}.json", o)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", type=Path)
    ap.add_argument("--test", choices=("win", "lose", "play", "scenes", "ai", "live"))
    ap.add_argument("--flags", help="campaign flags that count as set (a mission built to run alone); default: ask the campaign")
    ap.add_argument("--out", type=Path, default=ROOT / "out")
    a = ap.parse_args()
    spec = json.loads(a.spec.read_text())
    if a.test == "scenes":
        says = [(d["say"], [x for x in e["do"] if "spawn" in x]) for e in spec["events"] for d in e["do"] if "say" in d]
        spec["events"] = [{"id": f"scene_{i}", "when": {"said": says[i - 1][0]} if i else {"at": 0},
                           "do": [{k: v for k, v in x.items() if k != "attack"} for x in spawns] + [{"wait": 2}, {"say": name}]}
                          for i, (name, spawns) in enumerate(says)]
        spec["dialogs"] = {n: {**d, "calls": []} for n, d in spec["dialogs"].items()}
        spec["events"].append({"id": "scenes_end", "when": {"said": says[-1][0]}, "do": [{"end": "win"}]})
    elif a.test == "live":  # a film workshop: nothing happens by itself
        spec["events"], spec["startsWithCutscene"] = [{**e, "when": {"called": True}, "if": []} for e in spec["events"]], False
    elif a.test == "play":
        spec["events"] += spec["testPlay"]
    elif a.test in ("win", "lose"):
        done = next((o["done"] for o in spec["objectives"] if o.get("win")), {"hqLost": 2})
        end = {"set": done["flag"]} if a.test == "win" and "flag" in done else {"killAll": "structures", "slot": 2 if a.test == "win" else 1}
        # everything the mission can leave for the next ones, so that a campaign run shows whether it arrives there
        left = [x for f in dict.fromkeys(x["campaignFlag"] for e in spec["events"] for x in e["do"] if "campaignFlag" in x) for x in [{"campaignFlag": f}]]
        spec["events"].append({"id": "test_end", "when": {"at": spec.get("testAt", 100)}, "do": [{"message": f"TEST: {a.test}"}, *(left if a.test == "win" else []),
                               *({"objective": o["id"]} for o in spec["objectives"] if o.get("win") and a.test == "win"), end]})
    if a.flags is not None:
        spec["flagsSet"] = [f for f in a.flags.split(",") if f]
    m = Mission(spec)
    m.build()
    if a.test == "ai":
        lobby = json.loads((DUMP / "scenarios" / "HiveCity_Manufactorum_mp_2P_02_dropzone.json").read_text())
        slots = m.scenario["BattleSlotsConfig"]["BattleSlotConfigs"]["items"]
        me = next(s for s in slots if s["BattleSlotId"] == 1)
        me["AiConfig"] = next(s for s in lobby["BattleSlotsConfig"]["BattleSlotConfigs"]["items"] if s["BattleSlotId"] == 1)["AiConfig"]
        m.data["Triggers"][0]["Actions"].append(m.make("StartAIScriptingActionConfig", BattleSlotId=1))
    m.write(a.out / spec["id"])
    if m.moved:
        print("moved to free ground: " + "; ".join(dict.fromkeys(m.moved)))
    print(f"{spec['id']}: {len(spec['events'])} events, {len(m.dialogs)} dialogs, {len(m.texts)} texts -> {a.out / spec['id']}")


if __name__ == "__main__":
    main()
