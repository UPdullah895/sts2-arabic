using HextechRunes;

namespace HextechDownfall;

public sealed class AwakenedSecondBreathRune : DownfallRuneBase
{
    protected override string CharacterEntry => "AWAKENED";
    protected override int[] ActiveTurns => [2];
    protected override int ExtraCards => 2;
}
