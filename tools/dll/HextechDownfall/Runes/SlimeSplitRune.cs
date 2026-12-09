using HextechRunes;

namespace HextechDownfall;

public sealed class SlimeSplitRune : DownfallRuneBase
{
    protected override string CharacterEntry => "SLIMEBOSS";
    protected override int[] ActiveTurns => [1];
    protected override int ExtraCards => 2;
}
