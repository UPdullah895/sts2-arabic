using HextechRunes;

namespace HextechDownfall;

public sealed class HexaghostSixthFlameRune : DownfallRuneBase
{
    protected override string CharacterEntry => "HEXAGHOST";
    protected override int[] ActiveTurns => [1, 2, 3, 4, 5, 6];
    protected override int ExtraCards => 1;
}
