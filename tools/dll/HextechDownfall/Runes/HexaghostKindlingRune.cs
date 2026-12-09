using HextechRunes;

namespace HextechDownfall;

public sealed class HexaghostKindlingRune : DownfallRuneBase
{
    protected override string CharacterEntry => "HEXAGHOST";
    protected override int[] ActiveTurns => [1];
    protected override int ExtraCards => 1;
}
