using HextechRunes;

namespace HextechDownfall;

public sealed class HermitPactRune : DownfallRuneBase
{
    protected override string CharacterEntry => "HERMIT";
    protected override int[] ActiveTurns => [1, 2];
    protected override int ExtraCards => 1;
}
