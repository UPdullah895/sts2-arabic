using HextechRunes;

namespace HextechDownfall;

public sealed class GuardianModeShiftRune : DownfallRuneBase
{
    protected override string CharacterEntry => "GUARDIAN";
    protected override int[] ActiveTurns => [2];
    protected override int ExtraCards => 2;
}
