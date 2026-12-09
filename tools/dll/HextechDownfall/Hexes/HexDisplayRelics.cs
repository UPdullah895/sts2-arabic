using System.Collections.Generic;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.Entities.Relics;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Relics;
using HextechRunes;

namespace HextechDownfall;

/// <summary>Carrier relic for an enemy hex: it only provides the name, icon and hex text.</summary>
public abstract class DownfallHexDisplayRelic : RelicModel
{
    public override RelicRarity Rarity => RelicRarity.Event;

    protected abstract string IconName { get; }

    public override string PackedIconPath =>
        $"res://HextechDownfall/images/relics/{IconName}.png";
}

public sealed class DownfallVeilHexRelic : DownfallHexDisplayRelic
{
    protected override string IconName => "hexVeil";
}

public sealed class DownfallEmberHexRelic : DownfallHexDisplayRelic
{
    protected override string IconName => "hexEmber";
}

public sealed class DownfallIronOathHexRelic : DownfallHexDisplayRelic
{
    protected override string IconName => "hexIronOath";
}
