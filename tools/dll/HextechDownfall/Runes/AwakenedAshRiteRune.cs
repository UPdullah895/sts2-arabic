using HextechRunes;

namespace HextechDownfall;

public sealed class AwakenedAshRiteRune : DownfallRuneBase
{
    protected override string CharacterEntry => "AWAKENED";
    protected override int[] ActiveTurns => [1];
    protected override int ExtraCards => 1;
}
