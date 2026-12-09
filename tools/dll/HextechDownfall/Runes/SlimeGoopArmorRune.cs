using HextechRunes;

namespace HextechDownfall;

public sealed class SlimeGoopArmorRune : DownfallRuneBase
{
    protected override string CharacterEntry => "SLIMEBOSS";
    protected override int[] ActiveTurns => [1, 2];
    protected override int ExtraCards => 1;
}
