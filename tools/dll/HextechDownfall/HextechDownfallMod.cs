using System;
using System.Collections.Generic;
using Godot;
using HextechRunes;
using MegaCrit.Sts2.Core.Modding;

namespace HextechDownfall;

/// <summary>
/// Bridges HextechRunes (ARAM: Mayhem) to Downfall's characters.
/// Every rune registers through the public HextechRunes API at init time and gates
/// itself with IsAvailableForPlayer, so it only ever shows up for its own character.
/// </summary>
[ModInitializer("Initialize")]
public static class HextechDownfallMod
{
    public const string LogTag = "[HextechDownfall] ";
    public const string AssetModId = "HextechDownfall";

    private static readonly (Type type, HextechRarityTier tier)[] Roster =
    [
        (typeof(AutomatonOverclockRune), HextechRarityTier.Silver),
        (typeof(AutomatonEncodeSurgeRune), HextechRarityTier.Gold),
        (typeof(AutomatonBronzeAegisRune), HextechRarityTier.Prismatic),
        (typeof(AwakenedAshRiteRune), HextechRarityTier.Silver),
        (typeof(AwakenedSecondBreathRune), HextechRarityTier.Gold),
        (typeof(AwakenedChoirOfOneRune), HextechRarityTier.Prismatic),
        (typeof(ChampStanceMasteryRune), HextechRarityTier.Silver),
        (typeof(ChampCrowdRoarRune), HextechRarityTier.Gold),
        (typeof(ChampFinishersGraceRune), HextechRarityTier.Prismatic),
        (typeof(GuardianGemPolishRune), HextechRarityTier.Silver),
        (typeof(GuardianModeShiftRune), HextechRarityTier.Gold),
        (typeof(GuardianBulwarkProtocolRune), HextechRarityTier.Prismatic),
        (typeof(HermitCurseLedgerRune), HextechRarityTier.Silver),
        (typeof(HermitDeadOnFocusRune), HextechRarityTier.Gold),
        (typeof(HermitPactRune), HextechRarityTier.Prismatic),
        (typeof(HexaghostKindlingRune), HextechRarityTier.Silver),
        (typeof(HexaghostDividersMarkRune), HextechRarityTier.Gold),
        (typeof(HexaghostSixthFlameRune), HextechRarityTier.Prismatic),
        (typeof(SlimeSplitRune), HextechRarityTier.Silver),
        (typeof(SlimeAbsorbRune), HextechRarityTier.Gold),
        (typeof(SlimeGoopArmorRune), HextechRarityTier.Prismatic),
        (typeof(SneckoConfusionEngineRune), HextechRarityTier.Silver),
        (typeof(SneckoShedSkinRune), HextechRarityTier.Gold),
        (typeof(SneckoSerpentsGazeRune), HextechRarityTier.Prismatic),
    ];

    public static void Initialize()
    {
        var ok = new List<string>();
        foreach (var (type, tier) in Roster)
        {
            try
            {
                HextechRunesApi.RegisterPlayerRune(type, tier, PlayerRuneFlags.None,
                    characterPool: null, characterOrder: 0, tagKey: "COMPREHENSIVE",
                    assetModId: AssetModId);
                ok.Add(type.Name);
            }
            catch (Exception e)
            {
                GD.PrintErr(LogTag + type.Name + " failed: " + e.Message);
            }
        }

        var hexes = new List<string>();
        try
        {
            HextechRunesApi.RegisterEnemyHex<DownfallVeilHexRelic, DownfallVeilHexPower>(
                HextechRarityTier.Gold, 2, 3, 4, EnemyHexFlags.None, AssetModId, null);
            HextechRunesApi.RegisterEnemyHex<DownfallEmberHexRelic, DownfallEmberHexPower>(
                HextechRarityTier.Gold, 3, 4, 5, EnemyHexFlags.None, AssetModId, null);
            HextechRunesApi.RegisterEnemyHex<DownfallIronOathHexRelic, DownfallIronOathHexPower>(
                HextechRarityTier.Prismatic, 15, 20, 25, EnemyHexFlags.None, AssetModId, null);
            hexes.AddRange(["Veil", "Ember", "IronOath"]);
        }
        catch (Exception e)
        {
            GD.PrintErr(LogTag + "enemy hex registration failed: " + e.Message);
        }

        GD.Print(LogTag + $"registered {ok.Count}/{Roster.Length} runes, {hexes.Count}/3 enemy hexes");
    }
}
