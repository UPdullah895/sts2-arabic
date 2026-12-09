using HextechRunes;

namespace HextechDownfall;

public sealed class ChampStanceMasteryRune : DownfallRuneBase
{
    protected override string CharacterEntry => "CHAMP";
    protected override int[] ActiveTurns => [1];
    protected override int ExtraCards => 1;
}
