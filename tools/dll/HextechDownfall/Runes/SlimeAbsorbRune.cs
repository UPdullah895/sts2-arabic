using HextechRunes;

namespace HextechDownfall;

public sealed class SlimeAbsorbRune : DownfallRuneBase
{
    protected override string CharacterEntry => "SLIMEBOSS";
    protected override int[] ActiveTurns => [2];
    protected override int ExtraCards => 1;
}
