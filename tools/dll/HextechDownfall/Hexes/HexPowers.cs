using HextechRunes;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.Creatures;
using MegaCrit.Sts2.Core.ValueProps;
using MegaCrit.Sts2.Core.Entities.Powers;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Models.Cards;
using MegaCrit.Sts2.Core.Models.Powers;

namespace HextechDownfall;

/// <summary>Twilight Veil: the hexed enemy hits harder, scaling with the act tier.</summary>
public sealed class DownfallVeilHexPower : HextechPowerBase
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override decimal ModifyDamageAdditive(Creature? target, decimal amount, ValueProp props,
        Creature? dealer, CardModel? cardSource, CardPlay? cardPlay)
        => dealer != null && dealer == Owner && target != null
            ? amount + Amount
            : amount;
}

/// <summary>Ember Guard: the hexed enemy gains extra Block.</summary>
public sealed class DownfallEmberHexPower : HextechPowerBase
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override decimal ModifyBlockAdditive(Creature target, decimal block, ValueProp props,
        CardModel? cardSource, CardPlay? cardPlay)
        => target == Owner ? block + Amount : block;
}

/// <summary>Iron Oath: the hexed enemy takes less damage.</summary>
public sealed class DownfallIronOathHexPower : HextechPowerBase
{
    public override PowerType Type => PowerType.Buff;
    public override PowerStackType StackType => PowerStackType.Counter;

    public override decimal ModifyDamageAdditive(Creature? target, decimal amount, ValueProp props,
        Creature? dealer, CardModel? cardSource, CardPlay? cardPlay)
        => target != null && target == Owner
            ? System.Math.Max(0m, amount - Amount)
            : amount;
}
