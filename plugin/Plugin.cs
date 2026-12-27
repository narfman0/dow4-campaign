using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using Assets.Code.Campaign;
using Assets.Code.Campaign.Conditions;
using Assets.Code.Configs;
using BepInEx;
using BepInEx.Logging;
using BepInEx.Unity.IL2CPP;
using HarmonyLib;

namespace DoW4Campaign
{
    /// <summary>
    /// Adds campaigns to the game's campaign screen. Every plugins/DoW4Campaign/campaigns/*.json lists missions
    /// (scenario ids, which the Custom Maps plugin provides); this plugin makes a campaign of them out of a copy of the
    /// game's own tutorial campaign, so mission order, unlocking, autosaves and the result screen are the game's.
    /// Nothing is written to the game's files.
    /// </summary>
    [BepInPlugin("narfman0.dow4.campaign", "DoW4 Campaign", "0.1.0")]
    public sealed class Plugin : BasePlugin
    {
        internal static ManualLogSource L;

        public override void Load()
        {
            L = Log;
            var home = Path.GetDirectoryName(typeof(Plugin).Assembly.Location);
            Campaigns.Read(Path.Combine(home, "campaigns"));
            var h = new Harmony("narfman0.dow4.campaign");
            Stage.Read(Path.Combine(Paths.PluginPath, "DoW4CustomMaps", "maps"));
            Stage.Arm(h);
            FilmHost.Arm(h, Path.Combine(home, "film"), Path.Combine(Paths.PluginPath, "DoW4CustomMaps", "maps"));
            if (Campaigns.All.Count == 0)
            {
                L.LogInfo("No campaigns found.");
                return;
            }

            // the manager calls this at the end of its start-up, with the game's campaigns loaded and none restored yet
            h.Patch(AccessTools.Method(typeof(CampaignManager), "RestoreLatestCampaignState"),
                prefix: new HarmonyMethod(typeof(Campaigns), nameof(Campaigns.Add)));
            var texts = typeof(KingArt.Localization.Internal.Text.LocalizationTextManager);
            h.Patch(AccessTools.Method(texts, "LocalizeString"), postfix: new HarmonyMethod(typeof(Campaigns), nameof(Campaigns.Text)));
            h.Patch(AccessTools.Method(texts, "HasKey"), postfix: new HarmonyMethod(typeof(Campaigns), nameof(Campaigns.HasText)));
            h.Patch(AccessTools.Method(typeof(KingArt.Localization.Internal.LocalizationService), "HasKey"),
                postfix: new HarmonyMethod(typeof(Campaigns), nameof(Campaigns.HasText)));
            L.LogInfo("Campaigns armed: " + Campaigns.All.Count);
        }
    }

    internal sealed class Campaign
    {
        internal string Id;
        internal int Order;
        internal readonly List<(string Scenario, int Region, bool AutoStart)> Missions = new List<(string, int, bool)>();
    }

    internal static class Campaigns
    {
        const string Template = "campaign_tutorial";
        internal static readonly List<Campaign> All = new List<Campaign>();
        static readonly Dictionary<string, string> Texts = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        static readonly HashSet<string> Asked = new HashSet<string>();

        internal static void Read(string dir)
        {
            if (!Directory.Exists(dir))
            {
                return;
            }

            foreach (var file in Directory.GetFiles(dir, "*.json"))
            {
                try
                {
                    using var doc = JsonDocument.Parse(File.ReadAllText(file));
                    var r = doc.RootElement;
                    var c = new Campaign { Id = r.GetProperty("id").GetString(), Order = r.GetProperty("order").GetInt32() };
                    foreach (var m in r.GetProperty("missions").EnumerateArray())
                    {
                        c.Missions.Add((m.GetProperty("scenario").GetString(), m.GetProperty("region").GetInt32(),
                            !m.TryGetProperty("autoStart", out var auto) || auto.GetBoolean()));
                    }

                    foreach (var t in r.GetProperty("texts").EnumerateObject())
                    {
                        Texts[c.Id + t.Name] = t.Value.GetString();
                    }

                    All.Add(c);
                }
                catch (Exception e)
                {
                    Plugin.L.LogError("Campaign file " + Path.GetFileName(file) + " could not be used: " + e.Message);
                }
            }
        }

        public static void Add(CampaignManager __instance)
        {
            try
            {
                var known = __instance._campaignConfigs;
                CampaignConfigData template = null;
                for (var i = 0; known != null && i < known.Count; i++)
                {
                    template = known[i].Identifier == Template ? known[i] : template;
                }

                if (template == null)
                {
                    Plugin.L.LogError("The game's campaigns are not loaded (or '" + Template + "' is gone); no campaign added.");
                    return;
                }

                foreach (var c in All)
                {
                    if (__instance.GetCampaignConfig(c.Id) != null)
                    {
                        continue;
                    }

                    known.Add(Make(c, template));
                    Plugin.L.LogInfo("Campaign added: " + c.Id + " with " + c.Missions.Count + " missions");
                }
            }
            catch (Exception e)
            {
                Plugin.L.LogError("Campaigns could not be added: " + e);
            }
        }

        static CampaignConfigData Make(Campaign c, CampaignConfigData template)
        {
            var made = UnityEngine.Object.Instantiate(template);
            made.hideFlags = UnityEngine.HideFlags.HideAndDontSave;
            made.name = c.Id;
            made.Identifier = c.Id;
            made.Order = c.Order;
            made.CampaignIconIdentifier = "CampaignSpriteAtlas$$FACTIONSYMBOL_ADM";
            made.CampaignBackgroundIdentifier = "CampaignSpriteAtlas$$MAINMENU_CAMPAIGN_BANNER_ADM";
            made.CampaignWorldMapOverHeadIconIdentifier = "CampaignSpriteAtlas$$Icon_Campaign_AdeptusMechanicus";
            made.Dialogs = new CampaignDialogList();
            made.Movies = new MovieList();
            made.Decisions = new CampaignDecisionList();
            made.FlagConditions = new CampaignFlagConditionList();
            made.CampaignProgressTexts = new CampaignProgressTextList();
            made.CampaignWidgets = new CampaignWidgetList();
            made.Entries = new CampaignEntryList();
            string previous = null;
            for (var i = 0; i < c.Missions.Count; i++)
            {
                var m = c.Missions[i];
                var done = new CompletionPercentage { Value = 100 * (i + 1) / c.Missions.Count, SetValue = true };
                var entry = new CampaignEntry
                {
                    EditorDisplayName = "CampaignEntry - " + m.Scenario,
                    ScenarioIdentifier = m.Scenario,
                    RegionId = m.Region,
                    AutoStart = m.AutoStart,
                    NotPlayable = false,
                    CompletionPercentage = done,
                    UnlockConditions = After(previous),
                    OwnershipChanges = new Il2CppSystem.Collections.Generic.List<RegionOwnerShipConfig>(),
                };
                made.Entries.Add(entry.Cast<AbstractCampaignEntry>());
                previous = m.Scenario;
            }

            made.CampaignEndConditions = After(previous);
            return made;
        }

        /// <summary>"The mission is finished", as the game's own campaigns put it (its name says unlocked).</summary>
        static CampaignEntryUnlockConditionList After(string scenario)
        {
            var list = new CampaignEntryUnlockConditionList();
            if (scenario != null)
            {
                list.Add(new CampaignScenarioEntryUnlockedCondition
                {
                    EditorDisplayName = "CampaignScenarioEntryUnlockedCondition",
                    ScenarioIdentifier = scenario,
                    Inverse = false,
                }.Cast<AbstractCampaignUnlockCondition>());
            }

            return list;
        }

        public static void Text(string key, ref string __result)
        {
            if (key == null)
            {
                return;
            }

            if (Texts.TryGetValue(key, out var text))
            {
                __result = text;
                return;
            }

            if (key.StartsWith("speaker_", StringComparison.OrdinalIgnoreCase))
            {
                __result = Stage.Speaker(key) ?? __result;
                return;
            }

            // a key of ours without a text: say so once, so the spec can be completed
            foreach (var c in All)
            {
                if (key.IndexOf(c.Id, StringComparison.OrdinalIgnoreCase) >= 0 && Asked.Add(key))
                {
                    Plugin.L.LogInfo("no text for '" + key + "'");
                }
            }
        }

        public static void HasText(string key, ref bool __result)
        {
            __result = __result || (key != null && Texts.ContainsKey(key));
        }
    }
}
