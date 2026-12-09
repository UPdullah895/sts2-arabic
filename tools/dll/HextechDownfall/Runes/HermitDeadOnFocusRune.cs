using HextechRunes;

namespace HextechDownfall;

public sealed class HermitDeadOnFocusRune : DownfallRuneBase
{
    protected override string CharacterEntry => "HERMIT";
    protected override int[] ActiveTurns => [1];
    protected override int ExtraCards => 2;
}
