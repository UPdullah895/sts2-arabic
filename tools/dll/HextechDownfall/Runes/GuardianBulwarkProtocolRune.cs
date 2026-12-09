using HextechRunes;

namespace HextechDownfall;

public sealed class GuardianBulwarkProtocolRune : DownfallRuneBase
{
    protected override string CharacterEntry => "GUARDIAN";
    protected override int[] ActiveTurns => [1];
    protected override int ExtraCards => 2;
}
