using System.Collections.Generic;
using HextechRunes;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.Localization.DynamicVars;

namespace HextechDownfall;

/// <summary>
/// Shared plumbing for the bridge runes: every rune names the Downfall character it
/// belongs to and reuses the same "extra cards" shape, so balance stays predictable.
/// </summary>
public abstract class DownfallRuneBase : HextechRelicBase
{
    protected abstract string CharacterEntry { get; }

    /// <summary>Turn numbers (1-based) on which the bonus applies; empty means every turn.</summary>
    protected virtual int[] ActiveTurns => [1];

    protected virtual int ExtraCards => 1;

    protected override IEnumerable<DynamicVar> CanonicalVars =>
    [
        new CardsVar(ExtraCards)
    ];

    public override bool IsAvailableForPlayer(Player player)
        => player?.Character?.Id.Entry == CharacterEntry;

    public override decimal ModifyHandDraw(Player player, decimal count)
    {
        if (player != Owner)
            return count;

        int turn = player.PlayerCombatState?.TurnNumber ?? 0;
        int[] turns = ActiveTurns;
        bool active = turns.Length == 0 || System.Array.IndexOf(turns, turn) >= 0;
        return active ? count + DynamicVars.Cards.BaseValue : count;
    }
}
