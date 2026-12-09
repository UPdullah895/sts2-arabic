using HextechRunes;

namespace HextechDownfall;

public sealed class ChampCrowdRoarRune : DownfallRuneBase
{
    protected override string CharacterEntry => "CHAMP";
    protected override int[] ActiveTurns => [1, 2, 3];
    protected override int ExtraCards => 1;
}
