using HextechRunes;

namespace HextechDownfall;

public sealed class ChampFinishersGraceRune : DownfallRuneBase
{
    protected override string CharacterEntry => "CHAMP";
    protected override int[] ActiveTurns => [3];
    protected override int ExtraCards => 2;
}
